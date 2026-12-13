from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse as Response


class Account:
    def __init__(self, login: str):
        self.storage: IAccountDataSource | None = None
        self.login = login
        self.active_session: int | None = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> int | None:
        return self.active_session

    def withdraw(self, amount: float) -> Response:
        if self.storage is None:
            return Response.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return Response.NOT_LOGGED_RESPONSE

        response = self.storage.withdraw(self.login, self.active_session, amount)
        if response.code == Response.INCORRECT_SESSION:
            return Response.INCORRECT_SESSION_RESPONSE
        return self._balance_response(response, (Response.SUCCEED, Response.NO_MONEY))

    def deposit(self, amount: float) -> Response:
        if self.storage is None:
            return Response.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return Response.NOT_LOGGED_RESPONSE

        response = self.storage.deposit(self.login, self.active_session, amount)
        return self._balance_response(response, (Response.SUCCEED,))

    def get_balance(self) -> Response:
        if self.storage is None:
            return Response.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return Response.NOT_LOGGED_RESPONSE

        response = self.storage.get_balance(self.login, self.active_session)
        if response.code == Response.INCORRECT_SESSION:
            return Response(Response.INCORRECT_SESSION)
        return self._balance_response(response, (Response.SUCCEED,))

    @staticmethod
    def _balance_response(
        response: Response, amount_codes: tuple[int, ...]
    ) -> Response:
        if response.code == Response.CONNECTION_ERROR:
            return Response.CONNECTION_ERROR_RESPONSE
        if response.code == Response.NOT_LOGGED:
            return Response.NOT_LOGGED_RESPONSE
        if response.code == Response.UNDEFINED_ERROR:
            return response
        if response.code in amount_codes and isinstance(response.body, float):
            return Response(response.code, response.body)
        return Response(Response.INCORRECT_RESPONSE, response)

    def init_data_storage(self, accounts_data: IAccountDataSource | None) -> None:
        self.storage = accounts_data
