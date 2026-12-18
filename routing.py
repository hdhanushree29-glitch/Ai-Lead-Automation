def choose_action(lead, q, score):
    if q.opt_out:
        return "Opted-out", "No message sent: contact opted out."
    if q.sensitive or score.confidence < 0.65:
        return "Handed Over", "Human review required; automation paused."
    if score.score == "Hot":
        return "Follow-up Sent", "SIMULATED: Thanks for your interest. We can arrange a consultation; please share a suitable time. No meeting availability is assumed."
    if score.score == "Warm":
        return "Follow-up Sent", "SIMULATED: Thanks for reaching out. Could you share a little more about your requirements and preferred timeline?"
    return "Nurture", "No immediate sales follow-up; lead parked for low-touch nurture."
