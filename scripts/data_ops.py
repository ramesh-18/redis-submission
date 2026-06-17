import redis
import hashlib
import sys
import argparse

def get_val(key):
    return hashlib.sha256(key.encode()).hexdigest()

def seed(count, host='10.20.0.11', port=6379):
    rc = redis.RedisCluster(host=host, port=port, decode_responses=True)
    success = 0
    distribution = {} # master_node_name -> count
    
    for i in range(count):
        key = f"key:{i:04d}"
        val = get_val(key)
        try:
            rc.set(key, val)
            success += 1
            
            # Find node for the key
            node = rc.get_node_from_key(key)
            node_name = f"{node.host}:{node.port}"
            distribution[node_name] = distribution.get(node_name, 0) + 1
        except Exception as e:
            print(f"Failed to set {key}: {e}")
    
    print(f"Total keys inserted: {success}")
    print("Distribution across masters:")
    for node, c in distribution.items():
        print(f"  {node}: {c} keys")

def verify(count, host='10.20.0.11', port=6379):
    rc = redis.RedisCluster(host=host, port=port, decode_responses=True)
    missing = 0
    mismatch = 0
    for i in range(count):
        key = f"key:{i:04d}"
        expected = get_val(key)
        try:
            val = rc.get(key)
            if val is None:
                missing += 1
            elif val != expected:
                mismatch += 1
        except Exception as e:
            missing += 1
    
    if missing == 0 and mismatch == 0:
        print(f"PASS — {count}/{count} keys verified")
        return True
    else:
        print(f"FAIL — {missing} keys missing, {mismatch} values mismatched")
        return False

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["seed", "verify"])
    parser.add_argument("--keys", type=int, default=1000)
    parser.add_argument("--host", default='10.20.0.11')
    
    args = parser.parse_args()
    if args.command == "seed":
        seed(args.keys, args.host)
    elif args.command == "verify":
        if not verify(args.keys, args.host):
            sys.exit(1)
