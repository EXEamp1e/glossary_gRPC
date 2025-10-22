import os
import sys
import subprocess


def generate_proto():
    proto_dir = "proto"
    generated_dir = "src/generated"

    os.makedirs(generated_dir, exist_ok=True)

    try:
        result = subprocess.run([
            sys.executable, "-m", "grpc_tools.protoc",
            f"-I{proto_dir}",
            f"--python_out={generated_dir}",
            f"--grpc_python_out={generated_dir}",
            f"{proto_dir}/glossary.proto"
        ], check=True, capture_output=True, text=True)

    except subprocess.CalledProcessError as e:
        print(f"Ошибка генерации proto файлов: {e}")
        print(f"Stderr: {e.stderr}")
        sys.exit(1)

    fix_imports(generated_dir)


def fix_imports(generated_dir):
    for filename in os.listdir(generated_dir):
        if filename.endswith('.py'):
            filepath = os.path.join(generated_dir, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            content = content.replace(
                'import glossary_pb2 as glossary__pb2',
                'from src.generated import glossary_pb2 as glossary__pb2'
            )

            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)


if __name__ == '__main__':
    generate_proto()