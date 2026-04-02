import logging 
# logging.basicConfig(level=logging.INFO)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    # handlers=[
    #     # logging.FileHandler(log_file),
    #     logging.StreamHandler()
    # ]
)
logging.basicConfig(level=logging.INFO,)
def main():
    logging.info("Hello World!")

if __name__ == "__main__":
    main()