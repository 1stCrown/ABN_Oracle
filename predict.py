import joblib
import pandas as pd


def predict_one(
    raw_row,
    model_path="xgb_models.joblib"
):

    # Load Bundle
    bundle = joblib.load(model_path)

    # Separate Bundle
    classifier_model = bundle["classifier"]
    regressor_model = bundle["regressor"]
    price_model = bundle["price"]
    scaler = bundle["scaler"]
    features = bundle["features"]
    price_features = bundle["price_feature"]
    threshold = bundle["threshold"]

    # Match Features
    prediction_input = raw_row.reindex(
        columns=features,
        fill_value=0
    )

    # Scale Input
    prediction_input = scaler.transform(
        prediction_input
    )

    # Classifier Prediction
    probability = classifier_model.predict_proba(
        prediction_input
    )[:, 1][0]

    
    # Regression Prediction
    predicted_review_count = regressor_model.predict(
        prediction_input
    )[0]

    # Price Prediction
    price_input = raw_row.drop(
        columns=["price"],
        errors="ignore"
    )
    price_input = price_input.reindex(
        columns=price_features,
        fill_value=0
    )
    suggested_price = price_model.predict(
        price_input
    )[0]

    label = "Regular"
    confidence = probability
    if int(probability >= threshold) == 0:
        label = "Sporadic"
        confidence = 1 - probability
    

    return label, round(confidence, 2), round(predicted_review_count, 2), round(suggested_price, 2)