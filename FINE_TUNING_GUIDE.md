# 🎯 AI Agent Fine-Tuning Guide

This guide provides comprehensive instructions for fine-tuning your Accountants AI Agent to optimize performance, accuracy, and user experience.

## 🚀 **Quick Start**

### **1. Environment Setup**
```bash
# Set environment variables for fine-tuning
export AGENT_MODEL="gpt-4"
export AGENT_TEMPERATURE="0.3"
export AGENT_MAX_TOKENS="1000"
export ENABLE_RAG="true"
export ENABLE_CACHE="true"
```

### **2. Run Fine-Tuning Manager**
```bash
cd backend
python fine_tuning_manager.py
```

## 📊 **Fine-Tuning Parameters**

### **Core Parameters**

| Parameter | Description | Range | Default | Impact |
|-----------|-------------|-------|---------|---------|
| `temperature` | Controls response creativity | 0.0 - 1.0 | 0.3 | Higher = more creative, Lower = more focused |
| `max_tokens` | Maximum response length | 100 - 4000 | 1000 | Affects response completeness |
| `top_p` | Nucleus sampling | 0.1 - 1.0 | 0.9 | Controls response diversity |
| `frequency_penalty` | Reduces repetition | 0.0 - 2.0 | 0.1 | Prevents repetitive responses |
| `presence_penalty` | Encourages new topics | 0.0 - 2.0 | 0.1 | Promotes topic variety |

### **Context Management**

| Parameter | Description | Default | Optimization |
|-----------|-------------|---------|--------------|
| `MAX_CONVERSATION_HISTORY` | Previous messages to include | 6 | Balance context vs. token usage |
| `MAX_CONTEXT_LENGTH` | Maximum context tokens | 4000 | Prevent token overflow |
| `SIMILARITY_THRESHOLD` | RAG similarity threshold | 0.3 | Balance relevance vs. coverage |

### **Performance Tuning**

| Parameter | Description | Default | Impact |
|-----------|-------------|---------|---------|
| `MAX_RETRIES` | API retry attempts | 3 | Reliability vs. speed |
| `RETRY_DELAY` | Retry delay (seconds) | 1 | Rate limit handling |
| `REQUEST_TIMEOUT` | API timeout (seconds) | 30 | User experience |

## 🎨 **Response Type Optimization**

### **Tax Questions**
```python
tax_params = {
    "temperature": 0.1,  # Very focused for accuracy
    "max_tokens": 1200,  # Longer for detailed explanations
    "system_message": "You are a tax planning specialist..."
}
```

### **Accounting Analysis**
```python
accounting_params = {
    "temperature": 0.2,  # Balanced focus and creativity
    "max_tokens": 1000,  # Standard length
    "system_message": "You are an expert accountant..."
}
```

### **Business Consultation**
```python
consultation_params = {
    "temperature": 0.4,  # More creative for advice
    "max_tokens": 800,   # Concise responses
    "system_message": "You are a financial consultant..."
}
```

## 🔧 **Fine-Tuning Methods**

### **1. Parameter Optimization**

```python
from fine_tuning_manager import FineTuningManager

manager = FineTuningManager()

# Test different temperature values
test_queries = [
    "What are the tax benefits of forming an LLC?",
    "How do I calculate quarterly tax payments?",
    "What deductions can I take for my home office?"
]

optimized_params = manager.optimize_parameters(
    test_queries=test_queries,
    base_parameters={"max_tokens": 1000, "top_p": 0.9},
    optimization_target="latency"
)
```

### **2. A/B Testing**

```python
# Compare two parameter configurations
ab_results = manager.run_ab_test(
    test_name="temperature_comparison",
    variant_a_params={"temperature": 0.1, "max_tokens": 1000},
    variant_b_params={"temperature": 0.5, "max_tokens": 1000},
    test_queries=test_queries,
    iterations=10
)
```

### **3. Prompt Engineering**

```python
from services.prompt_engineering import PromptEngineeringService

prompt_engineer = PromptEngineeringService()

# Build enhanced prompt
enhanced_prompt = prompt_engineer.build_enhanced_prompt(
    query="What are the tax benefits of forming an LLC?",
    conversation_history=previous_messages,
    user_profile={"business_type": "LLC", "state": "California"},
    response_type="tax_question"
)
```

## 📈 **Performance Monitoring**

### **Key Metrics**

1. **Response Latency**: Target < 2000ms
2. **Success Rate**: Target > 95%
3. **User Satisfaction**: Target > 4.0/5.0
4. **Cache Hit Rate**: Target > 30%
5. **Context Usage**: Monitor conversation memory effectiveness

### **Monitoring Dashboard**

```python
# Generate performance report
report = manager.generate_fine_tuning_report(experiment_id=1)
print(json.dumps(report, indent=2))
```

## 🎯 **Optimization Strategies**

### **1. Query Classification**

Automatically classify queries to apply appropriate parameters:

```python
query_type = prompt_engineer.classify_query("What are the tax benefits of forming an LLC?")
# Returns: "tax_question"

# Apply specialized parameters
params = prompt_engineer.get_fine_tuning_parameters(query_type)
```

### **2. Context-Aware Responses**

Leverage conversation history and user profiles:

```python
context_info = {
    "conversation_history": previous_messages,
    "user_profile": user_profile,
    "session_info": session_data
}

result = await openai_service.generate_fine_tuned_response(
    prompt=query,
    context_info=context_info,
    response_type="tax_question"
)
```

### **3. Dynamic Parameter Adjustment**

Adjust parameters based on query complexity:

```python
def get_dynamic_parameters(query: str, user_profile: dict) -> dict:
    base_params = {"temperature": 0.3, "max_tokens": 1000}
    
    # Adjust for complex queries
    if len(query.split()) > 20:
        base_params["max_tokens"] = 1500
    
    # Adjust for user expertise level
    if user_profile.get("expertise_level") == "beginner":
        base_params["temperature"] = 0.2  # More focused
    
    return base_params
```

## 🔄 **Continuous Improvement**

### **1. Feedback Loop**

```python
# Record user feedback
manager.record_performance(
    experiment_id=experiment_id,
    query=query,
    response=response,
    latency=latency,
    user_rating=user_rating,  # 1-5 scale
    success=success
)
```

### **2. Automated Optimization**

```python
# Weekly parameter optimization
def weekly_optimization():
    # Get recent queries
    recent_queries = get_recent_queries(days=7)
    
    # Optimize parameters
    optimized_params = manager.optimize_parameters(
        test_queries=recent_queries,
        base_parameters=current_params
    )
    
    # Update configuration
    update_agent_config(optimized_params)
```

### **3. A/B Testing Pipeline**

```python
# Automated A/B testing
def run_ab_test_pipeline():
    # Test new parameters against baseline
    results = manager.run_ab_test(
        test_name="weekly_optimization",
        variant_a_params=current_params,
        variant_b_params=new_params,
        test_queries=standard_test_set,
        iterations=20
    )
    
    # Deploy winner if confidence > 0.8
    if results["confidence_level"] > 0.8:
        deploy_winner(results["winner"])
```

## 🛠️ **Advanced Fine-Tuning**

### **1. Custom Model Fine-Tuning**

For advanced users, consider fine-tuning a custom model:

```python
# Prepare training data
training_data = [
    {"prompt": "What are LLC tax benefits?", "completion": "LLCs offer..."},
    {"prompt": "How to calculate quarterly taxes?", "completion": "Quarterly taxes..."}
]

# Fine-tune custom model (requires OpenAI API access)
fine_tuned_model = await openai_service.fine_tune_model(
    training_data=training_data,
    model="gpt-3.5-turbo",
    hyperparameters={
        "n_epochs": 3,
        "batch_size": 3,
        "learning_rate_multiplier": 0.1
    }
)
```

### **2. Ensemble Methods**

Combine multiple models for better performance:

```python
async def ensemble_response(query: str, context: dict) -> str:
    # Generate responses from multiple configurations
    responses = []
    
    for config in model_configs:
        result = await openai_service.generate_fine_tuned_response(
            query, context, custom_parameters=config
        )
        responses.append(result["response_text"])
    
    # Combine responses (e.g., voting, averaging)
    final_response = combine_responses(responses)
    return final_response
```

### **3. Adaptive Learning**

```python
class AdaptiveAgent:
    def __init__(self):
        self.performance_history = []
        self.current_params = default_params
    
    async def adapt_parameters(self, query: str, user_feedback: int):
        # Update performance history
        self.performance_history.append({
            "query": query,
            "params": self.current_params,
            "feedback": user_feedback
        })
        
        # Adjust parameters based on feedback
        if user_feedback < 3:  # Poor feedback
            self.current_params["temperature"] *= 0.9  # More focused
        elif user_feedback > 4:  # Good feedback
            self.current_params["temperature"] *= 1.1  # More creative
```

## 📋 **Best Practices**

### **1. Start Conservative**
- Begin with low temperature (0.1-0.3) for accuracy
- Use moderate max_tokens (800-1200) for completeness
- Enable RAG and caching for performance

### **2. Test Thoroughly**
- Use diverse test queries covering all use cases
- Run A/B tests with sufficient sample sizes
- Monitor performance over time, not just initial results

### **3. Monitor and Iterate**
- Track key metrics continuously
- Gather user feedback systematically
- Update parameters based on data, not intuition

### **4. Document Changes**
- Keep detailed records of parameter changes
- Document the reasoning behind each change
- Maintain version control for configurations

## 🚨 **Common Pitfalls**

### **1. Over-Optimization**
- Don't optimize for a single metric at the expense of others
- Balance speed, accuracy, and user satisfaction
- Avoid overfitting to test data

### **2. Ignoring Context**
- Always consider conversation history
- Leverage user profiles for personalization
- Use RAG context when available

### **3. Static Parameters**
- Don't set parameters once and forget them
- Regularly review and update based on performance
- Adapt to changing user needs and patterns

## 🎉 **Success Metrics**

### **Target Performance**
- **Response Time**: < 2 seconds average
- **Accuracy**: > 95% correct responses
- **User Satisfaction**: > 4.2/5.0 average rating
- **Cache Hit Rate**: > 25% for similar queries
- **Context Usage**: > 80% of responses use conversation memory

### **Monitoring Dashboard**
```python
# Generate comprehensive report
report = {
    "performance_metrics": manager.get_experiment_performance(experiment_id),
    "ab_test_results": manager.get_recent_ab_tests(),
    "optimization_history": manager.get_optimization_history(),
    "recommendations": manager.get_optimization_recommendations()
}
```

## 🔗 **Integration with Existing System**

Your fine-tuning system integrates seamlessly with the existing conversation memory and RAG systems:

1. **Conversation Memory**: Fine-tuned responses leverage conversation history
2. **RAG System**: Enhanced prompts include relevant document context
3. **Caching**: Optimized responses are cached for future use
4. **User Profiles**: Personalization based on business type and location

## 📞 **Support and Troubleshooting**

### **Common Issues**

1. **High Latency**: Reduce max_tokens, increase cache usage
2. **Poor Accuracy**: Lower temperature, improve prompt engineering
3. **Repetitive Responses**: Increase frequency_penalty
4. **Context Overflow**: Reduce conversation history length

### **Getting Help**

- Check the fine-tuning logs: `backend/fine_tuning_data.db`
- Review performance reports: `manager.generate_fine_tuning_report()`
- Test with standard queries: Use the provided test sets
- Monitor system resources: Check API rate limits and token usage

---

**Ready to optimize your AI agent? Start with the quick setup and gradually implement advanced fine-tuning techniques for the best results!** 🚀 