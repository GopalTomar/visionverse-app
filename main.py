
import os
import argparse
import datetime
from src.file_processor import process_pdf, process_video
from src.indexer import initialize_database, add_to_index, add_video_to_index
from src.search import search_keyword, search_keyword_in_videos

def main():
    parser = argparse.ArgumentParser(description="Search for text within images in your research documents and spoken words in videos.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # PDF Indexing command
    index_parser = subparsers.add_parser("index", help="Index the PDF documents in the specified directory.")
    index_parser.add_argument("directory", type=str, help="The path to the directory containing your PDF documents.")

    # PDF Search command
    search_parser = subparsers.add_parser("search", help="Search for a keyword in the indexed PDF documents.")
    search_parser.add_argument("keyword", type=str, help="The keyword to search for in PDFs.")
    
    # Video Indexing command
    index_video_parser = subparsers.add_parser("index_video", help="Index the video files in the specified directory.")
    index_video_parser.add_argument("directory", type=str, help="The path to the directory containing your video files.")

    # Video Search command
    search_video_parser = subparsers.add_parser("search_video", help="Search for a spoken keyword in the indexed videos.")
    search_video_parser.add_argument("keyword", type=str, help="The keyword to search for in videos.")

    args = parser.parse_args()
    
    initialize_database()

    if args.command == "index":
        document_directory = args.directory
        for filename in os.listdir(document_directory):
            if filename.lower().endswith(".pdf"):
                pdf_path = os.path.join(document_directory, filename)
                print(f"--- Processing {pdf_path} ---")
                extracted_data = process_pdf(pdf_path)
                if extracted_data:
                    add_to_index(extracted_data)
        print("\nIndexing complete!")

    elif args.command == "search":
        results = search_keyword(args.keyword)
        if results:
            print(f"\nFound '{args.keyword}' in the following locations:")
            for result in results:
                print(f"  - Document: {result[0]}, Page: {result[1]}, Image: {result[2]}")
        else:
            print(f"\nNo results found for '{args.keyword}'.")
            
    elif args.command == "index_video":
        video_directory = args.directory
        for filename in os.listdir(video_directory):
            if filename.lower().endswith((".mp4", ".mov", ".avi", ".mkv")):
                video_path = os.path.join(video_directory, filename)
                extracted_data = process_video(video_path)
                if extracted_data:
                    add_video_to_index(extracted_data)
        print("\nVideo indexing complete!")
        
    elif args.command == "search_video":
        results = search_keyword_in_videos(args.keyword)
        if results:
            print(f"\nFound '{args.keyword}' in the following video locations:")
            for result in results:
                # Format timestamp for readability
                timestamp = str(datetime.timedelta(seconds=int(result[1])))
                print(f"  - Video: {result[0]}, Timestamp: {timestamp}")
        else:
            print(f"\nNo results found for '{args.keyword}' in videos.")

if __name__ == "__main__":
    main()
