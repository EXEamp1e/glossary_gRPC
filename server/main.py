import grpc
from concurrent import futures
import logging
from sqlalchemy.orm import Session
from generated import glossary_pb2_grpc, glossary_pb2
from database import SessionLocal, engine
import models

# Создание таблиц
models.Base.metadata.create_all(bind=engine)


class GlossaryServicer(glossary_pb2_grpc.GlossaryServiceServicer):
    def __init__(self):
        self.db = SessionLocal()

    def __del__(self):
        self.db.close()

    def GetAllTerms(self, request, context):
        """Получить список всех терминов"""
        try:
            skip = request.skip if request.skip else 0
            limit = request.limit if request.limit else 100

            terms = self.db.query(models.Term).offset(skip).limit(limit).all()
            total_count = self.db.query(models.Term).count()

            return glossary_pb2.GetAllTermsResponse(
                terms=[term.to_proto() for term in terms],
                total_count=total_count
            )
        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Error fetching terms: {str(e)}")
            return glossary_pb2.GetAllTermsResponse()

    def GetTerm(self, request, context):
        """Получить информацию о конкретном термине по ключевому слову"""
        try:
            term = self.db.query(models.Term).filter(
                models.Term.name == request.name
            ).first()

            if not term:
                context.set_code(grpc.StatusCode.NOT_FOUND)
                context.set_details("Term not found")
                return glossary_pb2.GetTermResponse()

            return glossary_pb2.GetTermResponse(term=term.to_proto())
        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Error fetching term: {str(e)}")
            return glossary_pb2.GetTermResponse()

    def CreateTerm(self, request, context):
        """Добавить новый термин с описанием"""
        try:
            # Проверяем, существует ли уже термин
            existing_term = self.db.query(models.Term).filter(
                models.Term.name == request.name
            ).first()

            if existing_term:
                context.set_code(grpc.StatusCode.ALREADY_EXISTS)
                context.set_details("Term already exists")
                return glossary_pb2.CreateTermResponse()

            db_term = models.Term(
                name=request.name,
                description=request.description
            )
            self.db.add(db_term)
            self.db.commit()
            self.db.refresh(db_term)

            return glossary_pb2.CreateTermResponse(term=db_term.to_proto())
        except Exception as e:
            self.db.rollback()
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Error creating term: {str(e)}")
            return glossary_pb2.CreateTermResponse()

    def UpdateTerm(self, request, context):
        """Обновить существующий термин"""
        try:
            db_term = self.db.query(models.Term).filter(
                models.Term.name == request.name
            ).first()

            if not db_term:
                context.set_code(grpc.StatusCode.NOT_FOUND)
                context.set_details("Term not found")
                return glossary_pb2.UpdateTermResponse()

            db_term.description = request.description
            self.db.commit()
            self.db.refresh(db_term)

            return glossary_pb2.UpdateTermResponse(term=db_term.to_proto())
        except Exception as e:
            self.db.rollback()
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Error updating term: {str(e)}")
            return glossary_pb2.UpdateTermResponse()

    def DeleteTerm(self, request, context):
        """Удалить термин из глоссария"""
        try:
            db_term = self.db.query(models.Term).filter(
                models.Term.name == request.name
            ).first()

            if not db_term:
                context.set_code(grpc.StatusCode.NOT_FOUND)
                context.set_details("Term not found")
                return glossary_pb2.DeleteTermResponse()

            self.db.delete(db_term)
            self.db.commit()

            return glossary_pb2.DeleteTermResponse(
                message="Term deleted successfully"
            )
        except Exception as e:
            self.db.rollback()
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Error deleting term: {str(e)}")
            return glossary_pb2.DeleteTermResponse()


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    glossary_pb2_grpc.add_GlossaryServiceServicer_to_server(
        GlossaryServicer(), server
    )
    server.add_insecure_port('[::]:50051')
    server.start()
    print("gRPC server started on port 50051")
    server.wait_for_termination()


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    serve()