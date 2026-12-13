from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.client.Client import Client

Client.get_account_manager  # Публичный доступ к менеджеру для тестов клиента.
IAuthorizationSource.ping  # Метод интерфейса и его реализация вызываются извне.
