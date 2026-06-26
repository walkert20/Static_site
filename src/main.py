from textnode import *
import os
import shutil
import sys

print("Hello World")
#http://localhost:8888

basepath = "/"
if len(sys.argv) > 1:
	basepath = sys.argv[1]


def main():
	temp = TextNode("This is some anchor text", "link", "https://www.boot.dev")

	print (temp.__repr__())
	if os.path.exists("./docs"):
		shutil.rmtree("./docs")
	copy_contents("static", "docs")
	generate_pages_recursive("content", "template.html", "docs", basepath)

def copy_contents(source_dir, destination_dir):
	if not (os.path.exists(source_dir)):
		raise Exception("Source directory does not exist.")

	if not os.path.exists(destination_dir):
		os.mkdir(destination_dir)

	items = os.listdir(source_dir)
	for item in items:
		item_path = os.path.join(source_dir, item)
		if os.path.isfile(item_path):
			dest_file_path = os.path.join(destination_dir, item)
			shutil.copy(item_path, dest_file_path)
		if os.path.isdir(item_path):
			new_dir = os.path.join(destination_dir, item)
			os.mkdir(new_dir)
			copy_contents(item_path, new_dir)
main()
