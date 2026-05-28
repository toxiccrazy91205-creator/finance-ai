from typing import Optional, TypeVar, Generic
from uuid import UUID
from django.db import models

T = TypeVar("T", bound=models.Model)


class BaseRepository(Generic[T]):
    def __init__(self, model_class: type[T]):
        self.model_class = model_class

    def get_by_id(self, id: UUID) -> Optional[T]:
        return self.model_class.objects.filter(id=id).first()

    def get_all(self):
        return self.model_class.objects.all()

    def create(self, **kwargs) -> T:
        return self.model_class.objects.create(**kwargs)

    def update(self, instance: T, **kwargs) -> T:
        for key, value in kwargs.items():
            setattr(instance, key, value)
        instance.save()
        return instance

    def delete(self, instance: T) -> None:
        instance.delete()

    def filter(self, **kwargs):
        return self.model_class.objects.filter(**kwargs)

    def count(self, **kwargs) -> int:
        return self.model_class.objects.filter(**kwargs).count()
