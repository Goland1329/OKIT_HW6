import os
from shutil import which

# The ping executable is called directly, with no shell.
import subprocess  # nosec B404

import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url: str):
        self.connection_uri = url

    def withdraw(self, login: str, session: int, balance: float) -> OperationResponse:
        return self._post(
            "/account/withdraw", {"login": login, "session": session, "amount": balance}
        )

    def deposit(self, login: str, session: int, amount: float) -> OperationResponse:
        return self._post(
            "/account/deposit", {"login": login, "session": session, "amount": amount}
        )

    def get_balance(self, login: str, session: int) -> OperationResponse:
        return self._post("/account/balance", {"login": login, "session": session})

    def register(self, login: str, password: str) -> OperationResponse:
        return self._post("/register", {"login": login, "password": password})

    def login(self, login: str, password: str) -> OperationResponse:
        return self._post("/login", {"login": login, "password": password})

    def logout(self, login: str, active_session: int) -> OperationResponse:
        return self._post(
            "/account/logout", {"login": login, "session": active_session}
        )

    def _post(self, path: str, data: dict[str, str | int | float]) -> OperationResponse:
        try:
            response = requests.post(
                f"{self.connection_uri}{path}", json=data, timeout=5
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except (
            requests.exceptions.ConnectionError,
            requests.exceptions.Timeout,
        ) as error:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(error))
        except requests.exceptions.RequestException as error:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(error))

    def ping(self, host: str, retry_count: int) -> bool:
        if not host or host.startswith(("-", "/")):
            return False
        windows = os.name == "nt"
        executable = which("ping.exe" if windows else "ping")
        if executable is None:
            return False

        count = max(1, retry_count)
        command = [executable, "-n" if windows else "-c", str(count), host]
        try:
            # The executable name is fixed, and the host is a single argument.
            result = subprocess.run(  # nosec B603
                command, capture_output=True, check=False, timeout=count + 5
            )
        except (OSError, subprocess.TimeoutExpired):
            return False
        return result.returncode == 0
