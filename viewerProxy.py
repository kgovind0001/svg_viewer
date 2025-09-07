#!/usr/bin/env python3
"""
A simple Python-based proxy for serving the viewer for the EPICS Archiver Appliance.

This allows you to host the SVG viewer separately and still proxy data requests
to the Archiver Appliance's retrieval endpoint.

Example Apache configuration:
<Directory /location_where_you_have_a_copy_of_the/svg_viewer>
    Options None
    AllowOverride None
    Order allow,deny
    Allow from all
    ExpiresActive On
    ExpiresDefault "access plus 5 minutes"
</Directory>
Alias "/archiveviewer/retrieval/ui/viewer" "/location_where_you_have_a_copy_of_the/svg_viewer"
ProxyPassMatch "^/archiveviewer/retrieval/(data|bpl)/(.+)" balancer://archiver/$1/$2

Then access the viewer at:
http://your_web_server/archiveviewer/retrieval/ui/viewer/archViewer.html
"""

import argparse
import http.server
import socketserver
from urllib.request import urlopen
from urllib.error import URLError, HTTPError


class Proxy(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        print(f"Received GET request: {self.path}")

        # Serve local viewer files
        if self.path.startswith('/retrieval/ui/viewer/'):
            filename = self.path[len('/retrieval/ui/viewer/'):].split('?')[0]
            self.path = filename
            return super().do_GET()

        # Proxy to Archiver Appliance for data or bpl requests
        elif self.path.startswith('/retrieval/'):
            proxied_path = self.path[len('/retrieval'):]
            proxied_url = retrievalURL + proxied_path

            print(f"Proxying request to: {proxied_url}")
            try:
                with urlopen(proxied_url) as response:
                    self.send_response(response.status)
                    for header in response.getheaders():
                        self.send_header(header[0], header[1])
                    self.end_headers()
                    self.copyfile(response, self.wfile)

            except HTTPError as e:
                self.send_error(e.code, f"HTTP error from retrieval URL: {e}")
            except URLError as e:
                self.send_error(502, f"Failed to reach retrieval URL: {e}")
            except Exception as e:
                self.send_error(500, f"Unexpected error: {e}")

        else:
            self.send_error(404, "Unknown request path")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Proxy server for EPICS Archiver Appliance SVG viewer")
    parser.add_argument('--port', type=int, default=16000, help="Port for the proxy server to listen on")
    parser.add_argument('--retrievalURL', type=str, default='http://localhost:17668/retrieval',
                        help="Base URL for the Archiver Appliance's retrieval endpoint")
    args = parser.parse_args()

    port = args.port
    retrievalURL = args.retrievalURL.rstrip('/')  # strip trailing slash if present

    print(f"Starting proxy on port {port}, forwarding /retrieval requests to {retrievalURL}")

    try:
        with socketserver.ForkingTCPServer(("", port), Proxy) as httpd:
            print(f"Serving at http://localhost:{port}/retrieval/ui/viewer/archViewer.html")
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down proxy server.")
    except Exception as e:
        print(f"Error starting server: {e}")
