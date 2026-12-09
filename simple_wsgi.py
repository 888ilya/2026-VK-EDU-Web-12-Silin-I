from urllib.parse import parse_qs

MAX_BODY_SIZE = 1024 * 1024  # 1 MB


def _format_params(title, params):
    lines = [f"{title}:"]
    if params:
        for k, v in params.items():
            lines.append(f"  {k} = {v}")
    else:
        lines.append("  (none)")
    return lines


def application(environ, start_response):
    method = environ.get("REQUEST_METHOD", "GET")
    query_string = environ.get("QUERY_STRING", "")
    get_params = parse_qs(query_string, keep_blank_values=True)

    try:
        content_length = max(0, int(environ.get("CONTENT_LENGTH") or 0))
    except ValueError:
        content_length = 0

    if content_length > MAX_BODY_SIZE:
        body = b"413 Payload Too Large\n"
        start_response("413 Payload Too Large", [
            ("Content-Type", "text/plain; charset=utf-8"),
            ("Content-Length", str(len(body))),
        ])
        return [body]

    post_params = {}
    if content_length > 0:
        content_type = environ.get("CONTENT_TYPE", "").split(";", 1)[0].strip().lower()
        if content_type != "application/x-www-form-urlencoded":
            body = b"415 Unsupported Media Type\n"
            start_response("415 Unsupported Media Type", [
                ("Content-Type", "text/plain; charset=utf-8"),
                ("Content-Length", str(len(body))),
            ])
            return [body]

        body_bytes = environ["wsgi.input"].read(content_length)
        post_params = parse_qs(body_bytes.decode("utf-8", errors="replace"), keep_blank_values=True)

    lines = [
        f"Method: {method}",
        "",
        *_format_params("GET parameters", get_params),
        "",
        *_format_params("POST parameters", post_params),
    ]
    response_body = ("\n".join(lines) + "\n").encode("utf-8")

    start_response("200 OK", [
        ("Content-Type", "text/plain; charset=utf-8"),
        ("Content-Length", str(len(response_body))),
    ])
    return [response_body]