"""고정 실험 태스크: 설정 텍스트에서 host/port를 JSON으로 추출."""

TASK_PROMPT_TEMPLATE = (
    "다음 설정 파일에서 host와 port 값을 추출해서 "
    'JSON 객체로 반환해줘: {config_text}'
)

TEST_CASES = [
    {
        "id": "case_01_simple",
        "config_text": "host=192.168.1.10\nport=8080",
        "expected": {"host": "192.168.1.10", "port": 8080},
    },
    {
        "id": "case_02_yaml_style",
        "config_text": "server:\n  host: db.internal.local\n  port: 5432",
        "expected": {"host": "db.internal.local", "port": 5432},
    },
    {
        "id": "case_03_json_style",
        "config_text": '{"connection": {"host": "10.0.0.5", "port": 443}}',
        "expected": {"host": "10.0.0.5", "port": 443},
    },
    {
        "id": "case_04_env_style",
        "config_text": "DB_HOST=prod-cluster.example.com\nDB_PORT=27017",
        "expected": {"host": "prod-cluster.example.com", "port": 27017},
    },
    {
        "id": "case_05_ini_style",
        "config_text": "[server]\nhost = localhost\nport = 3000",
        "expected": {"host": "localhost", "port": 3000},
    },
    {
        "id": "case_06_url_style",
        "config_text": "ENDPOINT=redis://cache-node-01:6379",
        "expected": {"host": "cache-node-01", "port": 6379},
    },
    {
        "id": "case_07_noisy_text",
        "config_text": (
            "# 운영 서버 설정 (수정 금지)\n"
            "host: api.internal.example.org\n"
            "port: 9090\n"
            "timeout: 30s\n"
        ),
        "expected": {"host": "api.internal.example.org", "port": 9090},
    },
]
