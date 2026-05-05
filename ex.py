






def get_flatten_jmespaths(obj, current_path=""):
    paths = {}
    if isinstance(obj, dict):
        for key, value in obj.items():
            safe_key = f'"{key}"' if "-" in key or " " in key else key
            new_path = f"{current_path}.{safe_key}" if current_path else safe_key
            paths.update(get_flatten_jmespaths(value, new_path))
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            new_path = f"{current_path}[{i}]"
            paths.update(get_flatten_jmespaths(item, new_path))
    else:
        paths[current_path] = obj
    return paths