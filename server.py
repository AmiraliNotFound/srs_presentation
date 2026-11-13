#!/usr/bin/env python3
"""
Shock Response Spectrum (SRS) Presentation Deck Server
University of Tehran - Department of Mechanical Engineering

High-performance, multi-threaded HTTP server with RFC 7233 HTTP Range Request
(HTTP 206 Partial Content) support for smooth, zero-stutter HTML5 MP4 video seeking.
"""

import os
import sys
import re
import socket
import webbrowser
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

class RangeRequestHandler(SimpleHTTPRequestHandler):
    """SimpleHTTPRequestHandler with complete HTTP 206 Range request support."""

    def end_headers(self):
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def send_head(self):
        if 'Range' not in self.headers:
            return super().send_head()

        path = self.translate_path(self.path)
        if not os.path.exists(path) or os.path.isdir(path):
            return super().send_head()

        try:
            f = open(path, 'rb')
            fs = os.fstat(f.fileno())
            total_size = fs.st_size
        except OSError:
            self.send_error(404, 'File not found')
            return None

        range_header = self.headers['Range'].strip()
        m = re.match(r'^bytes=(\d*)-(\d*)$', range_header)
        if not m:
            f.close()
            return super().send_head()

        raw_start, raw_end = m.groups()
        if raw_start and raw_end:
            start = int(raw_start)
            end = int(raw_end)
        elif raw_start:
            start = int(raw_start)
            end = total_size - 1
        elif raw_end:
            start = total_size - int(raw_end)
            end = total_size - 1
        else:
            f.close()
            return super().send_head()

        if start >= total_size or end >= total_size or start > end or start < 0:
            f.close()
            self.send_error(416, 'Requested Range Not Satisfiable')
            return None

        self.send_response(206)
        ctype = self.guess_type(path)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Range', f'bytes {start}-{end}/{total_size}')
        self.send_header('Content-Length', str(end - start + 1))
        self.send_header('Last-Modified', self.date_time_string(fs.st_mtime))
        self.end_headers()

        f.seek(start)
        self.copy_range(f, self.wfile, end - start + 1)
        f.close()
        return None

    def copy_range(self, infile, outfile, byte_count):
        remaining = byte_count
        bufsize = 64 * 1024
        while remaining > 0:
            chunk = infile.read(min(remaining, bufsize))
            if not chunk:
                break
            try:
                outfile.write(chunk)
            except (ConnectionResetError, BrokenPipeError):
                break
            remaining -= len(chunk)

    def log_message(self, format, *args):
        # Keep console clean during high-speed video seeking
        pass


def find_free_port(start_port=8000, max_port=8100):
    for port in range(start_port, max_port):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(('', port))
                return port
            except OSError:
                continue
    return start_port


def main():
    desired_port = 8000
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        desired_port = int(sys.argv[1])

    port = find_free_port(desired_port)

    # Change to root script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)

    server_address = ('', port)
    httpd = ThreadingHTTPServer(server_address, RangeRequestHandler)

    url = f"http://localhost:{port}/presentation/index.html"
    print("=" * 72)
    print("  SHOCK RESPONSE SPECTRUM (SRS) — PRESENTATION ENGINE")
    print("  Course: Mechanical Vibrations (Semester 5) — University of Tehran")
    print("=" * 72)
    print(f"  Streaming Server: http://localhost:{port}/")
    print(f"  Presentation URL: {url}")
    print("  HTTP 206 Partial Content (Byte Range Seeking): ENABLED")
    print("  Multi-threaded Video Dispatcher: ENABLED")
    print("=" * 72)
    print("  Opening presentation in default web browser...")
    print("  Press Ctrl+C to terminate the presentation server.")
    print("=" * 72)

    try:
        webbrowser.open(url)
    except Exception:
        pass

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping presentation server. Goodbye!")
        httpd.server_close()


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print(f"\n[FATAL ERROR] Server encountered an exception: {exc}")
        print("Traceback:")
        import traceback
        traceback.print_exc()
        try:
            input("\nPress Enter to close this window...")
        except Exception:
            pass
