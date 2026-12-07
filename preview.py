import os, hmac, base64
os.environ["LOCAL_TEST"]="1"
os.environ.pop("DATABASE_URL",None)
os.environ["SQLITE_PATH"]="/tmp/tdot_preview.sqlite3"
import app
from http.server import ThreadingHTTPServer

class PreviewHandler(app.Handler):
    def parse_request(self):
        if not super().parse_request():
            return False
        if self.path == "/health":
            return True
        password=os.environ.get("PREVIEW_PASSWORD","")
        expected="Basic "+base64.b64encode(("preview:"+password).encode()).decode()
        if password and hmac.compare_digest(self.headers.get("Authorization",""),expected):
            return True
        self.send_response(401)
        self.send_header("WWW-Authenticate",'Basic realm="Tdot Backdrops preview"')
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Length","0")
        self.end_headers()
        return False

if __name__=="__main__":
    app.init()
    ThreadingHTTPServer(("0.0.0.0",int(os.environ.get("PORT","8000"))),PreviewHandler).serve_forever()
