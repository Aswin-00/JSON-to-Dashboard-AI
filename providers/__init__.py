from .bedrock import BedrockModel

def call_bedrock(schema, sample, instruction):
    model = BedrockModel()
    return model.call_model(schema, sample, instruction)
