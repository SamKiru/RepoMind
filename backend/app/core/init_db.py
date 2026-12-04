from backend.app.core.database import Base, engine
from backend.app.models import Repository, RepositoryFile


def initialize_database():
    Base.metadata.create_all(bind=engine)

    print("Database tables created successfully!")
    print("Tables:", list(Base.metadata.tables.keys()))


if __name__ == "__main__":
    initialize_database()
