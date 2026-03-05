import random

def heart_rate():

    return random.randint(60,130)

def distress():

    hr = heart_rate()

    return hr > 110