from abc import ABC, abstractmethod

class BaseScheme(ABC):
    @abstractmethod
    def upload(self, idxs):
        pass
    
    @abstractmethod
    def get_response_chunks_num(self, response) -> int:
        """
        :param response: the response from upload method
        :return: the number of chunks in the response
        """
        pass