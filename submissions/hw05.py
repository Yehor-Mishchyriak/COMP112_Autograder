"""
Samvit Singhal
COMP 112-04 Introduction to Programming
2023-10-04
"""

# 1:
print('Question 1')


def remove_spaces(string):
    """
    Remove spaces from string.
    Parameters: string input
    Returns: string output w/out spaces
    """
    output = ""
    for char in string:
        if char != ' ':
            output += char
    return output


print(remove_spaces('hello '))
print(remove_spaces('I said , hello !'))
print(remove_spaces(' is anyone listening ?? '))


# 2:
print('\nQuestion 2')


def is_palindrome(string):
    """
    Tells if string is palindrome disregarding spaces
    Parameters: string input
    Returns: boolean True/False
    """
    no_space = remove_spaces(string)
    return no_space == no_space[::-1]


print(is_palindrome('a man a plan a canal panama '))
print(is_palindrome('moon '))
print(is_palindrome(' nurses run '))
print(is_palindrome(' tacocat '))
print(is_palindrome(' spatula dog '))
print(is_palindrome(' never odd or even '))
print(is_palindrome('k '))


# 3:
print('\nQuestion 3')


def finder(needle, haystack):
    """
    Finds the last index of a string in a bigger string
    Parameters: 2 strings; needle has fewer characters than haystack
    Returns: index value (integer)
    """
    output = -1
    for char in range(len(haystack) - 1):
        if haystack[char : char + len(needle)] == needle:
            output = char
    return output


print(finder('green ', 'orange red black '))
print(finder('ea ', 'heat the tea leaning back '))
print(finder('he ', 'heat the tea leaning back '))
print(finder('hea', 'heat the tea leaning back '))
print(finder('dog ', 'dog eat dog world '))

# 4:
print('\nQuestion 4')


def pyramid(n):
    """
    Creates a pyramid of dashes given a value
    Parameters: int input (n) for # of dashes in bottom row
    Returns: a pyramid of dashes w/ bottom row = n dashes
    """
    if n < 0 or n % 2 == 0:
        print('Invalid input. Please input an odd value greater than 1.')
    else:
        for i in range(1, n + 1, 2):
            spaces = ' ' * ((n - i) // 2)
            dash = '-' * i
            line = spaces + dash
            print(line)


pyramid(5)
pyramid(15)
pyramid(25)
