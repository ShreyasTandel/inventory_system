from abc import ABC, abstractmethod


class BaseDatabase(ABC):
    """ Abstact class created such that if in future multiple DB support is needed in the same application we extend easily
        But currently all the functions used in services are directly interacting with mongodb as of now
        (Just to reduce the scope for now)
    """

    @abstractmethod
    async def connect(self):
        pass

    @abstractmethod
    async def disconnect(self):
        pass

    @abstractmethod
    def get_db(self):
        pass