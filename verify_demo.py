"""Build and verify the Docker demo from Windows using a unique synthetic ticket."""
import http.client
import re
import subprocess
import sys
from time import monotonic, sleep
from urllib.parse import urlencode

HOST = "127.0.0.1"
PORT = 8765
TICKET = "The demo Wi-Fi router is offline and the team cannot work."


def compose(*args):
    subprocess.run(["docker", "compose", *args], check=True, timeout=600)


def request(path="/", fields=None, timeout=5):
    connection = http.client.HTTPConnection(HOST, PORT, timeout=timeout)
    try:
        if fields is None:
            connection.request("GET", path)
        else:
            connection.request("POST", "/", urlencode(fields),
                               {"Content-Type": "application/x-www-form-urlencoded"})
        response = connection.getresponse()
        return response.status, response.getheader("Location"), response.read().decode()
    finally:
        connection.close()


def ready():
    deadline = monotonic() + 40
    while monotonic() < deadline:
        try:
            status, _, body = request()
            if status == 200 and "New ticket" in body:
                return body
        except (OSError, http.client.HTTPException):
            pass
        sleep(1)
    raise RuntimeError("AgentOS did not become ready on port 8765.")


def submit(fields):
    status, location, _ = request(fields=fields, timeout=140)
    if status != 303 or not location or not location.startswith("/?id="):
        raise RuntimeError(f"Form submission failed with HTTP {status}.")
    return location


def main():
    try:
        compose("up", "--build", "-d")
        page = ready()
        token = re.search(r'name="token" value="([0-9a-f]+)"', page)
        run = re.search(r'name="id" value="([0-9a-f]+)"', page)
        if not token or not run:
            raise RuntimeError("Could not read the demo form.")
        fields = {"token": token[1], "id": run[1]}
        location = submit({**fields, "action": "submit", "ticket": TICKET})
        print(f"Synthetic run: {run[1]}", flush=True)
        if "Draft recommendation" not in request(location)[2]:
            raise RuntimeError("Ollama did not return a valid draft. Open the synthetic run in AgentOS for details.")
        submit({**fields, "action": "accept"})
        if "Saved decision" not in request(location)[2]:
            raise RuntimeError("The review decision was not saved.")
        compose("down")
        compose("up", "-d")
        ready()
        if "Saved decision" not in request(location)[2]:
            raise RuntimeError("The saved decision did not survive container recreation.")
        print(f"Passed: live inference, review, and persistence at http://{HOST}:{PORT}{location}")
        return 0
    except (OSError, RuntimeError, http.client.HTTPException, subprocess.SubprocessError) as error:
        print(f"Verification stopped: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
