from sqlalchemy import Column, Integer, String, Text
from .database import Base


class Term(Base):
    __tablename__ = "terms"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True, nullable=False)
    description = Column(Text, nullable=False)

    def to_proto(self):
        from generated import glossary_pb2
        return glossary_pb2.Term(
            id=self.id,
            name=self.name,
            description=self.description
        )