import os
import asyncio
import aiofiles
import aiofiles.os
from argparse import ArgumentParser
from pathlib import Path

def parse_args():
    parser = ArgumentParser(description='Recursively copy and sort files by extension.')
    parser.add_argument('src', type=str, nargs='?', help='Source directory path', default="src")
    parser.add_argument('dist', type=str, nargs='?', default='dist', help='Destination directory path')
    return parser.parse_args()

async def walkman(src, dist):
    tasks = []
    
    # Read directory contents asynchronously
    items = await aiofiles.os.listdir(src)
    
    for item in items:
        path_src = os.path.join(src, item)

        if await aiofiles.os.path.isdir(path_src):
            # Recursive call for subdirectories
            task = walkman(path_src, dist)
            tasks.append(task)
        elif await aiofiles.os.path.isfile(path_src):
            # Process file asynchronously
            task = process_file(path_src, item, dist)
            tasks.append(task)
    
    # Wait for all tasks to complete
    if tasks:
        await asyncio.gather(*tasks)

async def process_file(path_src, item, dist):
    """Process a single file asynchronously"""
    extension = Path(path_src).suffix[1:]
    
    if not extension:
        extension = "without_extension"

    dir_dist = os.path.join(dist, extension)

    # Create directory if it doesn't exist
    if not os.path.exists(dir_dist):
        os.makedirs(dir_dist)

    path_dist = os.path.join(dir_dist, item)

    try:
        # Copy file asynchronously
        async with aiofiles.open(path_src, 'rb') as src_file:
            content = await src_file.read()
            
        async with aiofiles.open(path_dist, 'wb') as dst_file:
            await dst_file.write(content)
            
        print(f'Copied {path_src} to {path_dist}')
    except Exception as e:
        print(f'Failed to copy {path_src} to {path_dist}: {e}')

    print(item)

async def main():
    args = parse_args()

    if not os.path.isdir(args.src):
        print(f"Source directory {args.src} does not exist.")
        return
    
    if not os.path.exists(args.dist):
        os.makedirs(args.dist)

    await walkman(args.src, args.dist)

    print(f"Files copied and sorted by extension to {args.dist}")

if __name__ == "__main__":
    asyncio.run(main())