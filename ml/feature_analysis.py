import numpy as np

def get_feature_importances(pipeline):
    """
    Extracts global feature importances from the trained pipeline preprocessor + classifier.
    """
    try:
        preprocessor = pipeline.named_steps.get("preprocessor")
        classifier = pipeline.named_steps.get("classifier")
        
        if not preprocessor or not classifier:
            return []
            
        # Extract feature names after transformation
        feature_names = []
        for name, trans, cols in preprocessor.transformers_:
            if name == "remainder" or trans == "drop":
                continue
            if hasattr(trans, "get_feature_names_out"):
                names = trans.get_feature_names_out(cols)
                feature_names.extend(names)
            elif hasattr(trans, "named_steps") and "encoder" in trans.named_steps:
                encoder = trans.named_steps["encoder"]
                names = encoder.get_feature_names_out(cols)
                feature_names.extend(names)
            else:
                feature_names.extend(cols)
                
        # Get raw importances from classifier
        if hasattr(classifier, "feature_importances_"):
            raw_scores = classifier.feature_importances_
        elif hasattr(classifier, "coef_"):
            raw_scores = np.abs(classifier.coef_[0])
        elif hasattr(classifier, "estimators_"):
            # For voting classifier, average importances if available
            scores_list = []
            for est in classifier.estimators_:
                if hasattr(est, "feature_importances_"):
                    scores_list.append(est.feature_importances_)
                elif hasattr(est, "coef_"):
                    scores_list.append(np.abs(est.coef_[0]))
            if scores_list:
                raw_scores = np.mean(scores_list, axis=0)
            else:
                return []
        else:
            return []
            
        # Pair feature names with importance
        if len(feature_names) == len(raw_scores):
            items = []
            for name, score in zip(feature_names, raw_scores):
                clean_name = name.replace("num__", "").replace("cat__", "").replace("_", " ").title()
                items.append({
                    "feature": clean_name,
                    "raw_feature": name,
                    "importance": round(float(score), 4),
                    "importance_percentage": round(float(score) * 100, 2)
                })
            # Sort descending
            items.sort(key=lambda x: x["importance"], reverse=True)
            return items
        return []
    except Exception:
        return []
