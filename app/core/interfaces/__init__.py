'''
Interfaces - Contratos del dominio
'''

from .data_source_interface import DataSourceInterface, DataSourceError
from .repository_interface import RepositoryInterface

__all__ = ['DataSourceInterface', 'DataSourceError', 'RepositoryInterface']