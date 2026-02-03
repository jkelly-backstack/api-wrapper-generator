# API Wrapper Generator

Generate Python API client libraries from specifications.

## Features

- Generate API client classes
- Define endpoints with methods and params
- JSON spec support
- Built-in HTTP error handling
- Ready-to-use code

## Usage

### Generate basic client
```bash
python api_wrapper_generator.py github -u https://api.github.com
```

### With endpoints
```bash
python api_wrapper_generator.py myapi -u https://api.example.com \
  -e "users:get:/users::List all users" \
  -e "user:get:/users/{id}::Get user by ID"
```

### From JSON spec
```bash
python api_wrapper_generator.py -j api_spec.json -o client.py
```

### Demo client
```bash
python api_wrapper_generator.py --demo
```

## JSON Spec Format

```json
{
  "name": "my-api",
  "base_url": "https://api.example.com/v1",
  "endpoints": [
    {
      "name": "users",
      "method": "get",
      "path": "/users",
      "params": ["since"],
      "description": "List users"
    }
  ]
}
```

## Generated Code Usage

```python
from client import MyApiClient

client = MyApiClient(api_key="your-key")
users = client.users(since="100")
print(users)
```

## Use Cases

- Rapid API client development
- Internal tool wrappers
- SDK generation
- Automation scripts

## Support

If this tool helps you, consider supporting development:
- GitHub Sponsors: @aidencole
- Ko-fi: ko-fi.com/aidencole
