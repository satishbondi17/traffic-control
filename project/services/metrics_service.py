def get_metrics():
    baseline = 8800
    rl = 12500

    return {
        "episodes_trained": 5000,
        "avg_reward_baseline": baseline,
        "avg_reward_rl": rl,
        "improvement_percent": round((rl - baseline) / baseline * 100, 1)
    }