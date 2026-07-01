import asyncio
import grpc
from concurrent import futures
import auth_service.src.auth_pb2 as auth_pb2
import auth_service.src.auth_pb2_grpc as auth_pb2_grpc
from auth_service.src.database import async_session_maker
from sqlalchemy import text

class AuthInternalServiceServicer(auth_pb2_grpc.AuthInternalServiceServicer):
    async def CheckUserStatus(self, request, context):
        user_id = request.user_id
        
        # Перевіряємо, чи існує юзер у базі auth_db
        async with async_session_maker() as session:
            result = await session.execute(
                text("SELECT id FROM users WHERE id = :id"), {"id": user_id}
            )
            user = result.fetchone()
            
        if user:
            # Юзер знайшовся — повертаємо успіх
            return auth_pb2.UserStatusResponse(is_exists=True, is_active=True)
        
        # Юзера немає в базі
        return auth_pb2.UserStatusResponse(is_exists=False, is_active=False)

async def serve():
    server = grpc.aio.server()
    auth_pb2_grpc.add_AuthInternalServiceServicer_to_server(AuthInternalServiceServicer(), server)
    
    # Слухаємо внутрішній порт 50051 для gRPC
    server.add_insecure_port('[::]:50051')
    print("🚀 Внутрішній gRPC Auth Server запущено на порту 50051...")
    await server.start()
    await server.wait_for_termination()

if __name__ == "__main__":
    asyncio.run(serve())