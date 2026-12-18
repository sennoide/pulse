#!/usr/bin/env python3
"""Call read-only Fitdays MCP tools and save a compact diagnostic JSON."""
import json, os, subprocess, sys, time

server = subprocess.Popen(
    ["/tmp/fitdays-mcp-go/fitdays-mcp"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    text=True, bufsize=1,
)
next_id = 0

def send(obj):
    server.stdin.write(json.dumps(obj, separators=(",", ":")) + "\n")
    server.stdin.flush()

def recv(want_id, timeout=45):
    deadline = time.time() + timeout
    while time.time() < deadline:
        line = server.stdout.readline()
        if not line:
            err = server.stderr.read()
            raise RuntimeError("Fitdays MCP server stopped: " + err[-3000:])
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        if msg.get("id") == want_id:
            if "error" in msg:
                raise RuntimeError(json.dumps(msg["error"], ensure_ascii=False))
            return msg.get("result", {})
    raise TimeoutError("Timed out waiting for Fitdays MCP response")

def request(method, params=None):
    global next_id
    next_id += 1
    send({"jsonrpc":"2.0", "id":next_id, "method":method, "params":params or {}})
    return recv(next_id)

def call_tool(name, arguments):
    result = request("tools/call", {"name":name, "arguments":arguments})
    if result.get("isError"):
        raise RuntimeError(json.dumps(result, ensure_ascii=False))
    return result

try:
    request("initialize", {"protocolVersion":"2025-03-26", "capabilities":{}, "clientInfo":{"name":"pulse-fitdays-diagnostic","version":"1.0"}})
    send({"jsonrpc":"2.0", "method":"notifications/initialized", "params":{}})
    tools = request("tools/list").get("tools", [])
    by_name = {t["name"]: t for t in tools}

    # Set up credentials only if the server exposes the documented tool.
    if "setup_credentials" in by_name:
        schema = by_name["setup_credentials"].get("inputSchema", {})
        props = schema.get("properties", {})
        args = {"email":os.environ["FITDAYS_EMAIL"], "password":os.environ["FITDAYS_PASSWORD"]}
        if "region" in props: args["region"] = os.environ.get("FITDAYS_REGION", "us")
        if "backend" in props: args["backend"] = os.environ.get("FITDAYS_BACKEND", "auto")
        setup = call_tool("setup_credentials", args)
    else:
        setup = {"note":"setup_credentials tool unavailable"}

    results = {"setup_credentials": setup}
    for name, args in [
        ("check_auth_status", {}),
        ("get_account", {}),
        ("list_users", {}),
        ("list_devices", {}),
        ("get_latest_weight", {"include_ext_data": True}),
        ("get_weight_history", {"limit": 10}),
        ("get_body_composition_summary", {}),
        ("get_auxiliary_history", {"collection":"impedance", "limit": 10}),
    ]:
        if name not in by_name:
            results[name] = {"unavailable":"tool not advertised by this connector version"}
            continue
        # Send only arguments accepted by the live tool schema.
        props = by_name[name].get("inputSchema", {}).get("properties", {})
        accepted = {k:v for k,v in args.items() if k in props}
        try:
            results[name] = call_tool(name, accepted)
        except Exception as exc:
            results[name] = {"diagnostic_error":str(exc)[:1500]}

    # MCP tool responses wrap JSON in content[0].text. Parse those text blocks
    # before searching for the measurement ID (walking the wrapper alone misses it).
    def walk(obj):
        if isinstance(obj, dict):
            yield obj
            for v in obj.values():
                yield from walk(v)
        elif isinstance(obj, list):
            for v in obj:
                yield from walk(v)

    def unwrap_mcp(value):
        if isinstance(value, dict):
            content = value.get("content")
            if isinstance(content, list):
                for block in content:
                    if isinstance(block, dict) and isinstance(block.get("text"), str):
                        text = block["text"].strip()
                        if text.startswith(("{", "[")):
                            try:
                                yield from walk(json.loads(text))
                            except json.JSONDecodeError:
                                pass
            yield from walk(value)
        else:
            yield from walk(value)

    data_id = None
    id_fields = ("data_id", "dataId", "app_data_id", "appDataId", "record_id", "recordId")
    for key in ("get_latest_weight", "get_weight_history"):
        for obj in unwrap_mcp(results.get(key, {})):
            for field in id_fields:
                if obj.get(field) not in (None, ""):
                    data_id = str(obj[field])
                    break
            if data_id:
                break
        if data_id:
            break

    if "get_body_composition_detail" in by_name and data_id:
        schema = by_name["get_body_composition_detail"].get("inputSchema", {})
        props = schema.get("properties", {})
        args = {}
        for field in id_fields:
            if field in props:
                args[field] = data_id
                break
        if not args:
            results["get_body_composition_detail"] = {
                "skipped": "Found measurement ID, but detail tool schema has no recognized ID parameter",
                "accepted_parameters": sorted(props.keys()),
            }
        else:
            try:
                results["get_body_composition_detail"] = call_tool("get_body_composition_detail", args)
            except Exception as exc:
                results["get_body_composition_detail"] = {"diagnostic_error": str(exc)[:1500]}
    else:
        results["get_body_composition_detail"] = {
            "skipped": "No measurement ID found in parsed latest/history response or detail tool unavailable"
        }

    with open(os.environ["RUNNER_TEMP"] + "/fitdays-detailed-diagnostic.json", "w", encoding="utf-8") as f:
        json.dump({"tools_advertised":sorted(by_name), "results":results}, f, ensure_ascii=False)
finally:
    try:
        server.stdin.close()
        server.terminate()
        server.wait(timeout=5)
    except Exception:
        server.kill()
