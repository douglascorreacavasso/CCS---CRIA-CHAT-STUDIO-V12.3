"""Converte somente DSL YAML Dify em JSON seguro para inspeção local."""
import json
import math

def parse_dify(source):
    if not isinstance(source, str) or not 0 < len(source.encode("utf-8")) <= 700000:
        raise ValueError("DSL deve ter até 700 KB.")
    try:
        import yaml
    except ImportError:
        raise ValueError("Leitor YAML opcional indisponível. Use JSON ou instale PyYAML conforme documentação.")
    class StrictLoader(yaml.SafeLoader):
        pass
    def mapping(loader, node, deep=False):
        out = {}
        for k, v in node.value:
            key = loader.construct_object(k, deep=deep)
            if not isinstance(key, str) or key in out or key in ("__proto__", "constructor", "prototype", "<<"):
                raise ValueError("Chave YAML duplicada, não textual ou não permitida.")
            out[key] = loader.construct_object(v, deep=deep)
        return out
    StrictLoader.add_constructor("tag:yaml.org,2002:map", mapping)
    try:
        depth = 0
        for i, event in enumerate(yaml.parse(source, Loader=StrictLoader)):
            if i > 100000 or isinstance(event, yaml.AliasEvent) or getattr(event, "anchor", None) or getattr(event, "tag", None):
                raise ValueError("Aliases, âncoras, tags explícitas ou estruturas excessivas não permitidos.")
            if isinstance(event, (yaml.MappingStartEvent, yaml.SequenceStartEvent)):
                depth += 1
                if depth > 40:
                    raise ValueError("DSL profunda demais.")
            elif isinstance(event, (yaml.MappingEndEvent, yaml.SequenceEndEvent)):
                depth -= 1
        data = yaml.load(source, Loader=StrictLoader)
    except yaml.YAMLError:
        raise ValueError("DSL YAML inválida; confira a exportação original.")
    def check(v):
        if isinstance(v, dict):
            for val in v.values():
                check(val)
        elif isinstance(v, list):
            for val in v:
                check(val)
        elif type(v) is int:
            if abs(v) > 9007199254740991:
                raise ValueError("Inteiro fora da precisão segura.")
        elif type(v) is float:
            if not math.isfinite(v) or (v.is_integer() and abs(v) > 9007199254740991):
                raise ValueError("Número fora da precisão segura.")
        elif v is not None and type(v) not in (bool, str):
            raise ValueError("Tipo YAML não representável em JSON. Use string explícita.")
    check(data)
    if not isinstance(data, dict) or data.get("kind") != "app":
        raise ValueError("Esperado DSL Dify kind: app.")
    result = json.dumps(data, ensure_ascii=False, allow_nan=False)
    if len(result) > 2000000:
        raise ValueError("JSON resultante excede limite.")
    return {"json": result}
