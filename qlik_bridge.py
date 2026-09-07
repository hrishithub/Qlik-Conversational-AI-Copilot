import websocket
import json


class QlikBridge:

    def __init__(self, url="ws://localhost:4848/app/"):
        self.url = url
        self.ws = None

        # Qlik handles
        self.doc_handle = None
        self.query_handle = None

        # JSON-RPC request ID
        self.request_id = 0

    # --------------------------------------------------
    # Connection
    # --------------------------------------------------

    def connect(self):
        self.ws = websocket.create_connection(self.url)

        # Qlik sends OnConnected when session starts
        while True:
            message = json.loads(self.ws.recv())

            if message.get("method") == "OnConnected":
                break

    # --------------------------------------------------
    # Generic Qlik Engine API call
    # --------------------------------------------------

    def call(self, handle, method, params):

        if self.ws is None:
            raise Exception("Not connected to Qlik Engine.")

        self.request_id += 1

        request = {
            "jsonrpc": "2.0",
            "id": self.request_id,
            "handle": handle,
            "method": method,
            "params": params
        }

        self.ws.send(json.dumps(request))

        while True:
            response = json.loads(self.ws.recv())

            # Ignore Qlik event messages
            if "method" in response:
                continue

            if "error" in response:
                raise Exception(response["error"])

            return response

    def get_apps(self):

        response = self.call(
            handle=-1,
            method="GetDocList",
            params=[]
        )

        return response["result"]["qDocList"]



    # --------------------------------------------------
    # Open Qlik App
    # --------------------------------------------------

    def open_app(self, app_name):

        response = self.call(
            handle=-1,
            method="OpenDoc",
            params=[app_name]
        )

        self.doc_handle = response["result"]["qReturn"]["qHandle"]

        return self.doc_handle

    # --------------------------------------------------
    # Get App Metadata
    # --------------------------------------------------    

    # def get_app_properties(self):
    #     if self.doc_handle is None:
    #         raise Exception("No Qlik app is open.")

    #     response = self.call(
    #         self.doc_handle,
    #         "GetAppProperties",
    #         []
    #     )

    #     return response["result"]["qProp"]

    # --------------------------------------------------
    # Get All Fields For Initial AI Context
    # --------------------------------------------------

    def get_app_fields(self):
        if self.doc_handle is None:
            raise Exception("No Qlik app is open.")

        response = self.call(
            self.doc_handle,
            "CreateSessionObject",
            [{
                "qInfo": {
                    "qType": "FieldList"
                },
                "qFieldListDef": {
                    "qShowSystem": False,
                    "qShowHidden": False,
                    "qShowSemantic": True,
                    "qShowSrcTables": True
                }
            }]
        )

        field_handle = response["result"]["qReturn"]["qHandle"]

        layout = self.call(
            field_handle,
            "GetLayout",
            []
        )

        return layout["result"]["qLayout"]["qFieldList"]["qItems"]

    # --------------------------------------------------
    # Get Field
    # --------------------------------------------------

    def get_field(self, field_name):

        if self.doc_handle is None:
            raise Exception("No Qlik app is open.")

        response = self.call(
            handle=self.doc_handle,
            method="GetField",
            params=[field_name]
        )

        return response["result"]["qReturn"]

    # --------------------------------------------------
    # Create HyperCube Query
    # --------------------------------------------------

    def create_query(self, dimensions, measures=None):

        if self.doc_handle is None:
            raise Exception("No Qlik app is open.")

        q_dimensions = []

        for field in dimensions:
            q_dimensions.append({
                "qDef": {
                    "qFieldDefs": [field]
                }
            })

        q_measures = []

        if measures:
            for measure in measures:
                q_measures.append({
                    "qDef": {
                        "qDef": measure
                    }
                })
        self.query_width = len(q_dimensions) + len(q_measures) 

        response = self.call(
            handle=self.doc_handle,
            method="CreateSessionObject",
            params=[{
                "qInfo": {
                    "qType": "BankingQuery"
                },
                "qHyperCubeDef": {
                    "qDimensions": q_dimensions,
                    "qMeasures": q_measures,
                    "qInitialDataFetch": [{
                        "qTop": 0,
                        "qLeft": 0,
                        "qHeight": 10,
                        "qWidth": self.query_width
                    }]
                }
            }]
        )

        self.query_handle = response["result"]["qReturn"]["qHandle"]

        return self.query_handle

    # --------------------------------------------------
    # Get HyperCube Data
    # --------------------------------------------------

    def get_data(self):

        if self.query_handle is None:
            raise Exception("No query object exists.")

        
        response = self.call(
            handle=self.query_handle,
            method="GetHyperCubeData",
            params=[
                "/qHyperCubeDef",
                [{
                    "qLeft": 0,
                    "qTop": 0,
                    "qWidth": self.query_width,
                    "qHeight": 10
                }]
            ]
        )

        return response["result"]["qDataPages"][0]["qMatrix"]

    # --------------------------------------------------
    # Apply Selection
    # --------------------------------------------------

    def select(self, field_name, value):

        field = self.get_field(field_name)

        field_handle = field["qHandle"]

        response = self.call(
            handle=field_handle,
            method="Select",
            params=[value, False]
        )

        return response["result"]["qReturn"]

    # --------------------------------------------------
    # Clear Selections
    # --------------------------------------------------

    def clear_selections(self):

        if self.doc_handle is None:
            raise Exception("No Qlik app is open.")

        self.call(
            handle=self.doc_handle,
            method="ClearAll",
            params=[]
        )

        return True

    # --------------------------------------------------
    # Close Connection
    # --------------------------------------------------

    def close(self):

        if self.ws:
            self.ws.close()

        self.ws = None


# ======================================================
# TEST
# ======================================================

if __name__ == "__main__":

    qlik = QlikBridge()

    try:

        qlik.connect()

        doc_handle = qlik.open_app("BankingCopilot.qvf")
        print("Doc Handle:", doc_handle)

        risk_field = qlik.get_field("RiskRating")
        print("Risk Field:", risk_field)

        query_handle = qlik.create_query("CustomerID")
        print("Query Handle:", query_handle)

        data = qlik.get_data()
        print("Initial Data:")
        print(json.dumps(data, indent=2))

        result = qlik.select("RiskRating", "High")
        print("Selection Result:", result)

        filtered_data = qlik.get_data()
        print("Filtered Data:")
        print(json.dumps(filtered_data, indent=2))

        result = qlik.clear_selections()
        print("Clear Result:", result)

        apps = qlik.get_apps()

        for app in apps:
            print(app)        


    finally:

        qlik.close()