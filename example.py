import time

def load_data():
    time.sleep(0.01)
    return list(range(100))

def validate(data):
    time.sleep(0.003)
    return [x for x in data if x % 2 == 0]

def process(data):
    time.sleep(0.005)
    return [x * 2 for x in data]

def save(data):
    time.sleep(0.004)

def main():
    data = load_data()
    clean = validate(data)
    result = process(clean)
    save(result)

main()
