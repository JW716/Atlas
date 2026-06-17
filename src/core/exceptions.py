#!/usr/bin/python3

class AtlasBaseError(Exception):
    def __init__(self, message='Atlas Base Error'):
        super().__init__(message)


class AtlasDeviceNotFoundError(AtlasBaseError):
    def __init__(self, message='Atlas Device Not Found Error'):
        super().__init__(message)


class AtlasConfigurationLoadingError(AtlasBaseError):
    def __init__(self, message='Atlas Configuration Loading Error'):
        super().__init__(message)