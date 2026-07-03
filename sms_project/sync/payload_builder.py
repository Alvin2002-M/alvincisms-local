from django.db.utils import DateTimeField,DateField,TimeField



def build_payload(instance,exclude = None):

    excluded = exclude or []
    payload = {}

    for field in instance._meta.fields:

        name = field.name

        if name not in excluded:
            continue

        value = getattr(instance,name)

        if field.is_related:
            value = value.id if value else None
        elif isinstance(field,(DateTimeField,DateField)):
            value = value.isoformat() if value else None
        elif isinstance(field,(TimeField)):
            value = value.isoformat() if value else None

        payload[name] = value
        
    return payload



