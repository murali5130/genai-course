import sys
from importlib import metadata
from groq import Client
from config import require_api_key

from config import ENV_PATH, settings

MIN_PYTHON_VERSION = (3, 11)
REQUIRED_PACKAGES = ['python-dotenv', 'groq', 'requests']

def report(status, message):
    print(f'[{status}] {message}')
    return status

def check_python():
    version = '.'.join(map(str, sys.version_info[:3]))
    if sys.version_info < MIN_PYTHON_VERSION:
        return report('FAIL', f'Python {version} is found, need 3.11 or newer')
    return report('PASS', f'Python {version} is found')

def check_venv():
    if sys.prefix == sys.base_prefix:
        return report('FAIL', 'virtual environment is not activated')
    return report('PASS', 'virtual environment is activated')

def check_packages():
    for package in REQUIRED_PACKAGES:
        worst = 'PASS'
        try:
            version = metadata.version(package)
            report('PASS', f'{package} {version} is installed' )
        except metadata.PackageNotFoundError:
            report("FAIL", f"{package} missing. Run: pip install -r requirements.txt")
            worst = 'FAIL'
        return worst
    
def check_env():
    if ENV_PATH.exists():
        return report('PASS', f'.env file found at {ENV_PATH}')
    return report('FAIL', f'.env file is missing at {ENV_PATH}, please create it')

def mask_key(key):
    return f'{key[:7]}...{key[-4:]}' if len(key) > 12 else "****"


def check_api_key():
    if settings.has_api_key:
        return report('PASS', f'GROQ_API_KEY is set to {mask_key(settings.groq_api_key)}')
    return report("WARN", "No API key set. Fine for today, needed from Week 4")

def live_test():
    try:
        client = Client(api_key = require_api_key())
        reply = client.chat.completions.create(
            model = settings.model_name,
            max_tokens = settings.max_tokens,
            messages=[{"role": "user", "content": "Reply with the single word: ready"}]
        )
        return report("PASS", f"Live call worked. Model said: {reply.choices[0].message.content}")
    except Exception as e:
        return report("FAIL", f"Live call failed: {type(e).__name__}: {e}")

def main():
    print('==GenAI Setup Check==')
    results = [
        check_python(),
        check_venv(),
        check_packages(),
        check_env(),
        check_api_key(),
    ]
    if '--live' in sys.argv:
        results.append(live_test())
    print('-----------------------')
    if "FAIL" in results:
        print('Some checks failed, please fix them before processing')
        return 1
    print('Result: setup is good')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())