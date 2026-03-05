from sklearn.ensemble import RandomForestClassifier
import numpy as np

X = np.array([
    [20,80],
    [90,10],
    [50,50],
    [100,20]
])

y = ["SAFE","HIGH","WARNING","HIGH"]

model = RandomForestClassifier()

model.fit(X,y)

def predict(crowd,light):

    return model.predict([[crowd,light]])[0]