import os
import logging
import time
import requests
from dotenv import load_dotenv

# OpenTelemetry imports
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from newrelic_telemetry_sdk import MetricClient, CountMetric

# Load environment variables
load_dotenv()

# Read environment variables
OTLP_ENDPOINT = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "https://otlp.nr-data.net:4317")
OTLP_API_KEY = os.getenv("OTEL_EXPORTER_OTLP_HEADERS", "").replace("api-key=", "")
SERVICE_NAME = os.getenv("OTEL_SERVICE_NAME", "chatbot-test-app")
NEW_RELIC_LOGS_ENDPOINT = "https://log-api.newrelic.com/log/v1"
NEW_RELIC_INSIGHTS_INSERT_KEY = os.getenv("NEW_RELIC_INSIGHTS_INSERT_KEY", "")

# --- Setup Tracing ---
if not isinstance(trace.get_tracer_provider(), TracerProvider):
    tracer_provider = TracerProvider()
    trace.set_tracer_provider(tracer_provider)
    trace_exporter = OTLPSpanExporter(endpoint=OTLP_ENDPOINT, headers={"api-key": OTLP_API_KEY})
    span_processor = BatchSpanProcessor(trace_exporter)
    tracer_provider.add_span_processor(span_processor)
else:
    print("TracerProvider is already set. Skipping initialization.")

tracer = trace.get_tracer(SERVICE_NAME)

# --- Setup New Relic Metrics ---
metric_client = MetricClient(license_key=NEW_RELIC_INSIGHTS_INSERT_KEY)

# --- Setup Logging ---
logger = logging.getLogger(SERVICE_NAME)
logger.setLevel(logging.INFO)

class NewRelicLogHandler(logging.Handler):
    def emit(self, record):
        log_entry = self.format(record)
        headers = {
            "Content-Type": "application/json",
            "Api-Key": OTLP_API_KEY
        }
        payload = {
            "message": log_entry,
            "logtype": "python",
            "timestamp": int(record.created * 1000),  # Convert to milliseconds
            "attributes": {
                "level": record.levelname,
                "name": record.name
            }
        }
        try:
            response = requests.post(NEW_RELIC_LOGS_ENDPOINT, json=[payload], headers=headers, timeout=5)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            print(f"Failed to send log to New Relic: {e}")

log_handler = NewRelicLogHandler()
log_handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
logger.addHandler(log_handler)

# --- Test Functions ---
def generate_traces():
    with tracer.start_as_current_span("conversation-thread") as span:
        span.set_attribute("http.method", "GET")
        span.set_attribute("http.url", "/test")
        logger.info("Trace started for conversation-thread")
        
        # Create a sub-span
        with tracer.start_as_current_span("conversation-thread-run") as sub_span:
            sub_span.set_attribute("process.type", "data_processing")
            time.sleep(1)  # Simulate some processing
            sub_span.add_event("Thread run completed")
            
        span.add_event("Thread completed")
    logger.info("Trace completed for conversation-thread")

    
def generate_new_relic_metrics():

    # Construct a CountMetric (sums values over an interval)
    metric = CountMetric(
        name="Custom/LLMTokenUsage",    # Name of the metric as it will appear in NR
        value=101,
        interval_ms=1000,        # Time in milliseconds between metric samples
     )       
    
    attributes={"Service.Name":"smart-document-chat-bot", 
        "model": "o4-mini", "user":"developer@example.com", "role":"developer"}
    response =metric_client.send_batch([metric], common={'attributes':attributes})
    
    if response.status != 202:
        print(f"Failed to send metrics to New Relic: {response.status}")
    else:
        print(f"Metrics sent to New Relic: {response.status}")
    
def generate_logs():
    logger.info("This is an info log")
    logger.warning("This is a warning log")
    logger.error("This is an error log")

# --- Main Execution ---
if __name__ == "__main__":
    print("Sending OpenTelemetry data to New Relic...")

    generate_traces()
    generate_new_relic_metrics()
    generate_logs()

    print("OpenTelemetry data sent successfully!")
