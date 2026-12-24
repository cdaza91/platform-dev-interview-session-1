import os

from chalice import Chalice

from chalicelib.cashflow_sync import CashflowHubspotSync

app = Chalice(app_name="cashflow-hubspot-sync")
app.debug = True

sync = CashflowHubspotSync()


@app.on_sqs_message(
    queue=os.environ.get("QUEUE_CASHFLOW_NAME", "cashflow-analysis-complete"),
    batch_size=10,
)
def handle_cashflow_complete(event):
    # Walk the batch and sync each cashflow result onto the HubSpot deal.
    for record in event:
        sync.process_record(record.to_dict())
