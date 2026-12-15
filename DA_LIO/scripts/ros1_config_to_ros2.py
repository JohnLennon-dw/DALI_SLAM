#!/usr/bin/env python3
"""Convert the frozen effective ROS1 YAML, without changing physical parameter values."""
import argparse
import sys
import yaml
TYPES = {
  "publish.path_en": "bool",
  "publish.scan_publish_en": "bool",
  "publish.dense_publish_en": "bool",
  "publish.scan_bodyframe_pub_en": "bool",
  "max_iteration": "int",
  "map_file_path": "string",
  "common.lid_topic": "string",
  "common.imu_topic": "string",
  "common.time_sync_en": "bool",
  "common.time_offset_lidar_to_imu": "double",
  "filter_size_corner": "double",
  "filter_size_surf": "double",
  "filter_size_map": "double",
  "cube_side_length": "double",
  "mapping.det_range": "float",
  "mapping.fov_degree": "double",
  "mapping.gyr_cov": "double",
  "mapping.acc_cov": "double",
  "mapping.b_gyr_cov": "double",
  "mapping.b_acc_cov": "double",
  "mapping.degeneracy": "double",
  "preprocess.blind": "double",
  "preprocess.lidar_type": "int",
  "preprocess.scan_line": "int",
  "preprocess.timestamp_unit": "int",
  "preprocess.scan_rate": "int",
  "point_filter_num": "int",
  "feature_extract_enable": "bool",
  "runtime_pos_log_enable": "bool",
  "mapping.extrinsic_est_en": "bool",
  "pcd_save.pcd_save_en": "bool",
  "pcd_save.interval": "int",
  "mapping.extrinsic_T": "vector<double>",
  "mapping.extrinsic_R": "vector<double>"
}

def flatten(data, prefix=""):
    if not isinstance(data, dict):
        raise ValueError("parameter YAML must be a mapping")
    out = {}
    for k, v in data.items():
        key = (prefix + "." + str(k) if prefix else str(k)).replace("/", ".")
        if isinstance(v, dict):
            items = flatten(v, key)
        else:
            items = {key: v}
        for name, value in items.items():
            if name in out:
                raise ValueError("duplicate parameter " + name)
            out[name] = value
    return out

def coerce(v, t):
    if t == "bool":
        if isinstance(v, bool): return v
        if type(v) is int and v in (0,1): return bool(v)
    elif t in ("int", "double", "float"):
        if type(v) in (float,int):
            if t == "int":
                if int(v) == v: return int(v)
            else: return float(v)
    elif t == "vector<double>":
        if isinstance(v,list) and all(type(x) in (float,int) for x in v): return [float(x) for x in v]
    elif t in ("string", "std::string") and isinstance(v,str): return v
    raise ValueError(f"invalid value {v!r} for {t}")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("input")
    p.add_argument("output")
    p.add_argument("--allow-unused",action="store_true")
    a=p.parse_args()
    with open(a.input) as f: raw=yaml.safe_load(f)
    if "/**" in raw and "ros__parameters" in raw["/**"]:
        raw=raw["/**"]["ros__parameters"]
    result={}
    for k,v in flatten(raw).items():
        if k not in TYPES:
            if not a.allow_unused: raise ValueError("unused/unknown parameter: "+k)
            print("unused: "+k,file=sys.stderr)
            continue
        result[k]=coerce(v,TYPES[k])
    for k,n in (("mapping.extrinsic_T",3),("mapping.extrinsic_R",9)):
        if len(result.get(k,[]))!=n: raise ValueError("missing/invalid "+k)
    with open(a.output,"w") as f: yaml.safe_dump({"/**":{"ros__parameters":result}},f,sort_keys=False)

if __name__=="__main__": main()
