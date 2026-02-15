#!/usr/bin/env python3
"""
Test script to verify CARLA simulator connection.
Run this AFTER starting the CARLA server:
    cd /home/jiong/Desktop/VisalAutoRacing/carla && ./CarlaUE4.sh

Usage:
    conda activate carla_racing
    python test_carla_connection.py
"""

import sys
import time


def test_carla_connection(host="localhost", port=2000, timeout=10):
    """Attempt to connect to CARLA server and print diagnostics."""
    print("=" * 60)
    print("  CARLA 0.9.15 Connection Test")
    print("=" * 60)
    print()

    # Check Python version
    print(f"[INFO] Python version: {sys.version}")
    print(f"[INFO] Target server:  {host}:{port}")
    print()

    # Try importing carla
    try:
        import carla
        print("[OK]   carla module imported successfully")
        if hasattr(carla, "__version__"):
            print(f"[OK]   carla version: {carla.__version__}")
    except ImportError as e:
        print(f"[FAIL] Cannot import carla module: {e}")
        print()
        print("Troubleshooting:")
        print("  1. Make sure you activated the conda environment:")
        print("       conda activate carla_racing")
        print("  2. Make sure carla is installed:")
        print("       pip install carla==0.9.15")
        return False

    # Try importing other dependencies
    for module_name in ["numpy", "pygame", "matplotlib"]:
        try:
            __import__(module_name)
            mod = sys.modules[module_name]
            ver = getattr(mod, "__version__", "unknown")
            print(f"[OK]   {module_name} {ver} imported successfully")
        except ImportError:
            print(f"[WARN] {module_name} not installed (pip install {module_name})")

    print()

    # Try connecting to CARLA server
    print(f"[INFO] Attempting connection to CARLA server at {host}:{port}...")
    print(f"[INFO] Timeout: {timeout} seconds")
    print()

    try:
        client = carla.Client(host, port)
        client.set_timeout(float(timeout))

        # Get server version
        server_version = client.get_server_version()
        client_version = client.get_client_version()
        print("[OK]   Connected to CARLA server!")
        print(f"[OK]   Server version: {server_version}")
        print(f"[OK]   Client version: {client_version}")

        # Check version match
        if server_version != client_version:
            print("[WARN] Version mismatch between server and client!")

        # Get world info
        world = client.get_world()
        map_name = world.get_map().name
        print(f"[OK]   Current map: {map_name}")

        # Get available maps
        available_maps = client.get_available_maps()
        print(f"[OK]   Available maps: {len(available_maps)}")
        for m in sorted(available_maps):
            print(f"         - {m}")

        # Get weather
        weather = world.get_weather()
        print(f"[OK]   Weather - Cloudiness: {weather.cloudiness:.0f}%, "
              f"Rain: {weather.precipitation:.0f}%, "
              f"Sun altitude: {weather.sun_altitude_angle:.1f} deg")

        # Count actors
        actors = world.get_actors()
        print(f"[OK]   Actors in scene: {len(actors)}")

        # Get spectator
        spectator = world.get_spectator()
        transform = spectator.get_transform()
        print(f"[OK]   Spectator position: "
              f"x={transform.location.x:.1f}, "
              f"y={transform.location.y:.1f}, "
              f"z={transform.location.z:.1f}")

        print()
        print("=" * 60)
        print("  ALL TESTS PASSED - CARLA is working correctly!")
        print("=" * 60)
        return True

    except RuntimeError as e:
        print(f"[FAIL] Connection failed: {e}")
        print()
        print("Troubleshooting:")
        print("  1. Is the CARLA server running?")
        print("       cd /home/jiong/Desktop/VisalAutoRacing/carla")
        print("       ./CarlaUE4.sh")
        print("  2. Is the server using the default port (2000)?")
        print("  3. Check firewall settings")
        print("  4. Try running CARLA with: ./CarlaUE4.sh -prefernvidia")
        return False

    except Exception as e:
        print(f"[FAIL] Unexpected error: {type(e).__name__}: {e}")
        return False


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Test CARLA connection")
    parser.add_argument("--host", default="localhost",
                        help="CARLA server host")
    parser.add_argument("--port", type=int, default=2000,
                        help="CARLA server port")
    parser.add_argument("--timeout", type=int, default=10,
                        help="Connection timeout in seconds")
    args = parser.parse_args()

    success = test_carla_connection(args.host, args.port, args.timeout)
    sys.exit(0 if success else 1)
