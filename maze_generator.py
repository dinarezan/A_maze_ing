from validator import configuration


if __name__ == "__main__":
    config = configuration('config.txt')
    if config is not None:
        print(config)
