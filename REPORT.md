# Задание 4. RPC. gRPC. Protobuf
**Выполнил студент группы P4207 Князев Илья.**

**Ссылка на репозиторий: https://github.com/EXEamp1e/glossary_gRPC**

## Развертывание
1. Устанавливаем необходимые зависимости:
```bash
pip install -r requirements.txt
```
2. Генерируем код из .proto:
```bash
python generate_proto.py
```
3. Запуск сервера:
```bash
python server/main.py
```
4. Запуск клиента:
```bash
python client/client.py
```
3. Также можно использовать Docker:
```bash
docker-compose up --build
```