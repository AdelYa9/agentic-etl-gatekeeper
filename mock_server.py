# Import the HTTP server classes from the standard library to build the endpoint.
from http.server import HTTPServer, BaseHTTPRequestHandler
# Import the json library to parse the complex filter we will send.
import json

# Define a custom handler class that inherits from BaseHTTPRequestHandler.
class QueryHandler(BaseHTTPRequestHandler):
    
    # Define the specific method handler for the RFC 10008 'QUERY' verb.
    def do_QUERY(self):
        # Extract the content length from the headers to know exactly how many bytes to read.
        content_length = int(self.headers['Content-Length'])
        # Read the raw binary data from the request body based on that exact length.
        post_data = self.rfile.read(content_length)
        
        # Send a 200 OK HTTP status code back to the client to acknowledge receipt.
        self.send_response(200)
        # Set the 'Content-type' header to indicate we are returning JSON data.
        self.send_header('Content-type', 'application/json')
        # Close the HTTP headers section so the body response can begin.
        self.end_headers()
        
        # Open a dictionary to package our server's simulated response.
        response = {
            # Echo back the HTTP method to mathematically prove the 'QUERY' verb worked.
            "method_received": self.command,
            # Decode the binary payload to UTF-8, parse it, and echo it back.
            "data_received": json.loads(post_data.decode('utf-8'))
        # Close the response dictionary.
        }
        
        # Convert the dictionary to a JSON string, encode it to bytes, and send it.
        self.wfile.write(json.dumps(response).encode('utf-8'))

# Instantiate the HTTP server, binding it to localhost on port 8080.
server = HTTPServer(('localhost', 8080), QueryHandler)
# Print a startup message to the console so you know the server is active.
print("Trust & Safety Core listening for QUERY requests on port 8080...")
# Start the server's main loop to continuously listen for your pipeline's requests.
server.serve_forever()