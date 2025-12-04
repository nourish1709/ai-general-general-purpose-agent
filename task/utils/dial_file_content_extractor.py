import io
from pathlib import Path

import pdfplumber
import pandas as pd
from aidial_client import Dial
from bs4 import BeautifulSoup


class DialFileContentExtractor:

    def __init__(self, endpoint: str, api_key: str):
        #TODO:
        # Set Dial client with endpoint as base_url and api_key
        self.dial_client = Dial(base_url=endpoint, api_key=api_key)

    def extract_text(self, file_url: str) -> str:
        #TODO:
        # 1. Download with Dial client file by `file_url` (files -> download)
        # 2. Get downloaded file name and content
        # 3. Get file extension, use for this `Path(filename).suffix.lower()`
        # 4. Call `__extract_text` and return its result
        download_response = self.dial_client.files.download(file_url)
        content = download_response.get_content()
        filename = download_response.filename
        extension = Path(filename).suffix.lower()
        return self.__extract_text(content, extension, filename)

    def __extract_text(self, file_content: bytes, file_extension: str, filename: str) -> str:
        """Extract text content based on file type."""
        #TODO:
        # Wrap in `try-except` block:
        # try:
        #   1. if `file_extension` is '.txt' then return `file_content.decode('utf-8', errors='ignore')`
        #   2. if `file_extension` is '.pdf' then:
        #       - load it with `io.BytesIO(file_content)`
        #       - with pdfplumber.open PDF files bites
        #       - iterate through created pages and create array with extracted page text
        #       - return it joined with `\n`
        #   3. if `file_extension` is '.csv' then:
        #       - decode `file_content` with encoding 'utf-8' and errors='ignore'
        #       - create csv buffer from `io.StringIO(decoded_text_content)`
        #       - read csv with pandas (pd) as dataframe
        #       - return dataframe to markdown (index=False)
        #   4. if `file_extension` is in ['.html', '.htm'] then:
        #       - decode `file_content` with encoding 'utf-8' and errors='ignore'
        #       - create BeautifulSoup with decoded html content, features set as 'html.parser' as `soup`
        #       - remove script and style elements: iterate through `soup(["script", "style"])` and `decompose` those scripts
        #       - return `soup.get_text(separator='\n', strip=True)`
        #   5. otherwise return it as decoded `file_content` with encoding 'utf-8' and errors='ignore'
        # except:
        #   print an error and return empty string
        try:
            if file_extension == '.txt':
                return file_content.decode('utf-8', errors='ignore')
            if file_extension == '.pdf':
                bytesio = io.BytesIO(file_content)
                with pdfplumber.open(bytesio) as pdf:
                    pages_content: list[str] = [page.extract_text() for page in pdf.pages if page]
                    return '\n\n'.join(pages_content)
            if file_extension == '.csv':
                decoded_text_content = file_content.decode('utf-8', errors='ignore')
                with io.StringIO(decoded_text_content) as csvfile:
                    data_frame = pd.read_csv(csvfile)
                    return data_frame.to_markdown(index=False)
            if file_extension in ['.html', '.htm']:
                decoded_text_content = file_content.decode('utf-8', errors='ignore')
                soup = BeautifulSoup(decoded_text_content, 'html.parser')
                for elem in soup(["script", "style"]):
                    elem.decompose()

                return soup.get_text(separator='\n', strip=True)

            else:
                # Fallback: try to decode as text
                return file_content.decode('utf-8', errors='ignore')

        except Exception as e:
            print(f"Error extracting text from {filename}: {str(e)}")
            return ''
