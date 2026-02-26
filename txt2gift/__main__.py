try:
    from txt2gift.app import run
except ImportError:
    from app import run  # type: ignore

if __name__ == "__main__":
    run()
