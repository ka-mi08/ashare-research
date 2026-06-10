def test_package_importable_and_versioned():
    import ashare
    assert ashare.__version__ == "0.0.1"
