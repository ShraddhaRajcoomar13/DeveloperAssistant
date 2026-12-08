
import torch

# Create two matrices
a = torch.tensor([[1.0, 2.0], [3.0, 4.0]])
b = torch.tensor([[5.0, 6.0], [7.0, 8.0]])

# Matrix multiplication
result = torch.matmul(a, b)

print("Result:")
print(result)

print("\nDevice:", result.device)
print("PyTorch operational:", torch.is_tensor(result))
