#!/usr/bin/env python3
"""
API Wrapper Generator - Generate Python API client libraries.
"""

import json
import argparse
from typing import Dict, List


def generate_base_class(name: str, base_url: str) -> str:
    """Generate base API client class."""
    return f'''"""Auto-generated API client for {name}."""

import requests
from typing import Dict, List, Optional


class {name.replace('-', '_').title().replace('_', '')}Client:
    """API client for {name}."""
    
    def __init__(self, api_key: str = None, base_url: str = "{base_url}"):
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        if api_key:
            self.session.headers.update({{"Authorization": f"Bearer {{api_key}}"}})
    
    def _request(self, method: str, endpoint: str, **kwargs) -> Dict:
        """Make API request."""
        url = f"{{self.base_url}}{{endpoint}}"
        response = self.session.request(method, url, **kwargs)
        response.raise_for_status()
        return response.json()
    
    def get(self, endpoint: str, params: Dict = None) -> Dict:
        """GET request."""
        return self._request("GET", endpoint, params=params)
    
    def post(self, endpoint: str, data: Dict = None) -> Dict:
        """POST request."""
        return self._request("POST", endpoint, json=data)
    
    def put(self, endpoint: str, data: Dict = None) -> Dict:
        """PUT request."""
        return self._request("PUT", endpoint, json=data)
    
    def delete(self, endpoint: str) -> Dict:
        """DELETE request."""
        return self._request("DELETE", endpoint)
    
    # Add custom methods below
    pass


if __name__ == "__main__":
    client = {name.replace('-', '_').title().replace('_', '')}Client()
    print("API client generated successfully!")
'''


def generate_endpoint(name: str, method: str, path: str, 
                     params: List[str] = None, description: str = "") -> str:
    """Generate endpoint method."""
    method_upper = method.upper()
    param_str = ", " + ", ".join(params) if params else ""
    
    return f'''
    def {name.replace('-', '_')}(self{param_str}) -> Dict:
        """{description}"""
        params = {{}}
        {chr(10).join([f"params['{p}'] = {p}" for p in params]) if params else ""}
        return self.{method_lower}("{path}", params=params)
'''.replace('{', '{{').replace('}', '}}')


def generate_full_client(api_name: str, base_url: str, endpoints: List[Dict]) -> str:
    """Generate complete API client with endpoints."""
    
    # Generate endpoint methods
    endpoint_methods = ""
    for ep in endpoints:
        method_name = ep.get('name', ep['path'].split('/')[-1])
        method = ep.get('method', 'get')
        path = ep['path']
        desc = ep.get('description', f"Call {path}")
        params = ep.get('params', [])
        
        endpoint_methods += f'''
    def {method_name}(self{', ' + ', '.join(params) if params else ''}) -> Dict:
        """{desc}"""
        params = {{{', '.join([f"'{p}': {p}" for p in params]) if params else ''}}}
        return self.{method}("{path}", params=params)
'''
    
    return f'''"""Auto-generated API client for {api_name}."""

import requests
from typing import Dict, List, Optional


class {api_name.replace('-', '_').title().replace('_', '')}Client:
    """API client for {api_name}."""
    
    def __init__(self, api_key: str = None, base_url: str = "{base_url}"):
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        if api_key:
            self.session.headers.update({{"Authorization": f"Bearer {{api_key}}"}})
        self._request = self._make_request
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict:
        """Make API request."""
        url = f"{{self.base_url}}{{endpoint}}"
        response = self.session.request(method, url, **kwargs)
        response.raise_for_status()
        return response.json()
    
    def get(self, endpoint: str, params: Dict = None) -> Dict:
        """GET request."""
        return self._request("GET", endpoint, params=params)
    
    def post(self, endpoint: str, data: Dict = None) -> Dict:
        """POST request."""
        return self._request("POST", endpoint, json=data)
    
    def put(self, endpoint: str, data: Dict = None) -> Dict:
        """PUT request."""
        return self._request("PUT", endpoint, json=data)
    
    def delete(self, endpoint: str) -> Dict:
        """DELETE request."""
        return self._request("DELETE", endpoint){endpoint_methods}


if __name__ == "__main__":
    client = {api_name.replace('-', '_').title().replace('_', '')}Client()
    # Example usage:
    # data = client.users(id="123")
    # print(data)
'''


def main():
    parser = argparse.ArgumentParser(
        description="Generate Python API client libraries"
    )
    parser.add_argument('name', nargs='?', help='API name (e.g., github, stripe)')
    parser.add_argument('-u', '--base-url', help='Base URL for API')
    parser.add_argument('-e', '--endpoint', action='append', 
                       help='Add endpoint (format: name:method:path:param1,param2:description)')
    parser.add_argument('-o', '--output', help='Output file')
    parser.add_argument('-j', '--json', help='Generate from JSON spec file')
    parser.add_argument('--demo', action='store_true', help='Generate demo client')
    
    args = parser.parse_args()
    
    if args.demo:
        # Generate demo with GitHub-like API
        endpoints = [
            {'name': 'users', 'method': 'get', 'path': '/users', 'params': ['since'], 'description': 'List users'},
            {'name': 'user', 'method': 'get', 'path': '/users/{username}', 'params': [], 'description': 'Get user'},
            {'name': 'repos', 'method': 'get', 'path': '/user/repos', 'params': ['visibility', 'per_page'], 'description': 'List repositories'},
        ]
        client_code = generate_full_client('example-api', 'https://api.example.com/v1', endpoints)
        print(client_code)
        return
    
    if args.json:
        with open(args.json, 'r') as f:
            spec = json.load(f)
        name = spec.get('name', 'api-client')
        base_url = spec.get('base_url', 'https://api.example.com')
        endpoints = spec.get('endpoints', [])
        client_code = generate_full_client(name, base_url, endpoints)
        if args.output:
            with open(args.output, 'w') as f:
                f.write(client_code)
            print(f"Saved to {args.output}")
        else:
            print(client_code)
        return
    
    if args.name:
        base_url = args.base_url or 'https://api.example.com'
        
        endpoints = []
        if args.endpoint:
            for ep in args.endpoint:
                parts = ep.split(':')
                name = parts[0]
                method = parts[1] if len(parts) > 1 else 'get'
                path = parts[2] if len(parts) > 2 else '/'
                param_str = parts[3] if len(parts) > 3 else ''
                params = [p.strip() for p in param_str.split(',') if p.strip()]
                desc = parts[4] if len(parts) > 4 else f"Call {path}"
                endpoints.append({
                    'name': name, 'method': method, 'path': path, 
                    'params': params, 'description': desc
                })
        
        if endpoints:
            client_code = generate_full_client(args.name, base_url, endpoints)
        else:
            client_code = generate_base_class(args.name, base_url)
        
        if args.output:
            with open(args.output, 'w') as f:
                f.write(client_code)
            print(f"Saved to {args.output}")
        else:
            print(client_code)
        return
    
    parser.print_help()


if __name__ == "__main__":
    main()
