import re

import azure.functions as func
import datetime
import json
import logging
import os
from datetime import UTC, datetime
import time
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.data.tables import TableServiceClient


app = func.FunctionApp()
credential = DefaultAzureCredential()

endpointChat = os.getenv("AI_FOUNDRY_ENDPOINT")
endpointTable = os.getenv("TABLE_ENDPOINT")
my_agent = os.getenv("AGENT_NAME")
my_version = os.getenv("AGENT_VERSION")


project_client = AIProjectClient(
    endpoint=endpointChat,
    credential=credential,
)
table_service = TableServiceClient(
    endpoint=endpointTable,
    credential=credential
)

openai_client = project_client.get_openai_client()

table_client = table_service.get_table_client(
    table_name="ConversationHistory"
)


def load_history(session_id):
    
    
    filter_query = f"PartitionKey eq '{session_id}'"

    entities = table_client.query_entities(filter_query)

    history = []

    for entity in sorted(entities, key=lambda x: x["RowKey"]):
        history.append({
            "role": entity["Role"],
            "content": entity["Content"]
        })

    return history






@app.route(route="triggerforFAQ", auth_level=func.AuthLevel.FUNCTION)
def triggerforFAQ(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('Python HTTP trigger function processed a request.')

    user_timestamp = datetime.now(UTC).strftime("%Y%m%d%H%M%S%f")
    
    try:
        data = req.get_json()
    except:
        return func.HttpResponse(
            json.dumps({
                "error":"INVALID JSON"
            }),
            status_code = 400,
             mimetype="application/json"
        )

    session_id = data.get("session_id","")
    if not session_id:
        return func.HttpResponse(
            json.dumps({
                "error":"No session_id provided"
            }),
            status_code = 400,
             mimetype="application/json"
        )
    
    question = data.get("question","")
    if not question:
        return func.HttpResponse(
            json.dumps({
                "error":"No question provided"
            }),
            status_code = 400,
             mimetype="application/json"
        )
    
    history = load_history(session_id)


    history.append({
        "role": "user",
        "content": question
    })
    starttime = time.time()
    try:
        response = openai_client.responses.create(
            input=history,
            extra_body={"agent_reference": {"name": my_agent, "version": my_version, "type": "agent_reference"}},
        )
    except Exception as e:
        logging.error(
        "FAQ Request Failed",
        extra={
            "custom_dimensions": {
                "session_id": session_id,
                "question": question,
                "error_type": str(type(e)),
                "error_message": str(e),
                "status": "failed"
            }
        }
)
    responsetime = round(time.time() - starttime, 2)
        
    assistant_timestamp = datetime.now(UTC).strftime("%Y%m%d%H%M%S%f")

    answer = response.output_text

    logging.info(
        "FAQ Request Processed",
        extra={
            "custom_dimensions": {
                "session_id": session_id,
                "question": question,
                "response_time_seconds": responsetime,
                "history_messages": len(history),
                "answer_length": len(answer.split()),
                "status": "success"
            }
        }
    )
    answer = re.sub(r'【\d+:\d+†source】', '', answer).strip()
    table_client.create_entity({
        "PartitionKey": session_id,
        "RowKey": user_timestamp,
        "Role": "user",
        "Content": question
    })    
    table_client.create_entity({
        "PartitionKey": session_id,
        "RowKey": assistant_timestamp,
        "Role": "assistant",
        "Content": answer
    })
    return func.HttpResponse(
        json.dumps({
            "response": answer,
            "response_time": responsetime,

        }),
        status_code=200,
        mimetype="application/json"
    )


