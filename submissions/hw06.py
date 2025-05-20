"""
Samvit Singhal
COMP 112-04 Introduction to Programming
2023-10-20
"""


def find_negatives(val_list):
	"""
	Parameters: input list; output list
	Outputs a list of indices where element at index is negative number
	"""
	negative_indices = []
	for i in range(len(val_list)):
		if val_list[i] < 0:
			negative_indices.append(i)
	return negative_indices


print("Question 1 tests")
test1 = [-1, 2, -4, 3]
print(test1)
print(find_negatives(test1))
test2 = [1, 2, 3, 4, 5]
print(test2)
print(find_negatives(test2))
test3 = [-1, 2, 3, 4, -5]
print(test3)
print(find_negatives(test3))


def min_val(floats):
	"""
	Parameters: input list of floats; output float
	Returns the lowest float value in a list of floats
	"""
	minimum = float('inf')
	for element in floats:
		if element < minimum:
			minimum = element
	return minimum


print("\nQuestion 2 tests")
print(min_val([0.0, 10.0]))
print(min_val([20.1, -1.5, 3.4]))
print(min_val([70.0, 60.0, 80.1, 95.0]))


def sum_some(sum_list):
	"""
	Parameters: input list; output int
	Adds all numbers in a list until 0. Subsequent numbers are not added
	"""
	summation = 0
	for element in sum_list:
		if element > 0:
			summation += element
		elif element < 0:
			summation = summation
		else:
			break
	return summation


print("\nQuestion 3 tests")
print(sum_some([1, 2, -3, 4, 5]))
print(sum_some([1, 2, -3, 4, 5, 0, 100, 200]))


def remove_some(val_list, remove_list):
	"""
	Parameters: inputs 2 lists; outputs 1 list
	Removes the elements of remove_list from the elements of val_list. Places elements in a new list
	"""
	new_list = []
	for element in val_list:
		if element not in remove_list:
			new_list.append(element)
	return new_list


print("\nQuestion 4a tests")
val1 = [1, 2, 3, 4, 5, 6]
remove1 = [1, 3, 6]
print("Remove", remove1, "from", val1)
print(remove_some(val1, remove1))
val2 = [1, 2, 3, 4, 5, 6]
remove2 = [7, 8]
print("Remove", remove2, "from", val2)
print(remove_some(val2, remove2))
val3 = ['A', 'B', 'C', 'C', 'D', 'C']
remove3 = ['C']
print("Remove", remove3, "from", val3)
print(remove_some(val3, remove3))


def remove_some_inplace(val_list, remove_list):
	"""
	Parameters: inputs 2 lists, outputs 1 list
	Removes the elements of remove_list from the elements of val_list. Modifies  elements of val_list
	"""
	index = 0
	while index < len(val_list):
		if val_list[index] in remove_list:
			val_list.pop(index)
		else:
			index += 1
	return val_list


print("\nQuestion 4b tests")
val1 = [1, 2, 3, 4, 5, 6]
remove1 = [1, 3, 6]
print("Remove", remove1, "from", val1)
print(remove_some_inplace(val1, remove1))
val2 = [1, 2, 3, 4, 5, 6]
remove2 = [7, 8]
print("Remove", remove2, "from", val2)
print(remove_some_inplace(val2, remove2))
val3 = ['A', 'B', 'C', 'C', 'D', 'C']
remove3 = ['C']
print("Remove", remove3, "from", val3)
print(remove_some_inplace(val3, remove3))
