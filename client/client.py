import grpc
from generated import glossary_pb2, glossary_pb2_grpc


class GlossaryClient:
    def __init__(self, host='localhost', port=50051):
        self.channel = grpc.insecure_channel(f'{host}:{port}')
        self.stub = glossary_pb2_grpc.GlossaryServiceStub(self.channel)

    def get_all_terms(self, skip=0, limit=100):
        """Получить список всех терминов"""
        request = glossary_pb2.GetAllTermsRequest(skip=skip, limit=limit)
        return self.stub.GetAllTerms(request)

    def get_term(self, name):
        """Получить информацию о конкретном термине"""
        request = glossary_pb2.GetTermRequest(name=name)
        return self.stub.GetTerm(request)

    def create_term(self, name, description):
        """Добавить новый термин"""
        request = glossary_pb2.CreateTermRequest(
            name=name,
            description=description
        )
        return self.stub.CreateTerm(request)

    def update_term(self, name, description):
        """Обновить существующий термин"""
        request = glossary_pb2.UpdateTermRequest(
            name=name,
            description=description
        )
        return self.stub.UpdateTerm(request)

    def delete_term(self, name):
        """Удалить термин"""
        request = glossary_pb2.DeleteTermRequest(name=name)
        return self.stub.DeleteTerm(request)

    def close(self):
        self.channel.close()


def main():
    client = GlossaryClient()

    try:
        # Пример использования
        print("=== Создание терминов ===")
        create_response = client.create_term(
            "API",
            "Application Programming Interface - интерфейс программирования приложений"
        )
        print(f"Создан термин: {create_response.term.name}")

        create_response = client.create_term(
            "gRPC",
            "Google Remote Procedure Call - фреймворк для удаленного вызова процедур"
        )
        print(f"Создан термин: {create_response.term.name}")

        print("\n=== Получение всех терминов ===")
        all_terms = client.get_all_terms()
        for term in all_terms.terms:
            print(f"{term.name}: {term.description}")

        print("\n=== Получение конкретного термина ===")
        term_response = client.get_term("API")
        print(f"Найден термин: {term_response.term.description}")

        print("\n=== Обновление термина ===")
        update_response = client.update_term(
            "API",
            "Обновленное описание: Application Programming Interface"
        )
        print(f"Обновлен термин: {update_response.term.name}")

        print("\n=== Удаление термина ===")
        delete_response = client.delete_term("gRPC")
        print(delete_response.message)

    except grpc.RpcError as e:
        print(f"gRPC ошибка: {e.details()}")
    finally:
        client.close()


if __name__ == '__main__':
    main()