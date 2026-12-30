from pathlib import Path

import requests


def download_file(url, output_path):

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary_path = output_path.with_suffix(
        output_path.suffix + ".part"
    )

    with requests.get(
        url,
        stream=True,
        timeout=(10, 120)
    ) as response:

        response.raise_for_status()

        with open(temporary_path, "wb") as file:

            for chunk in response.iter_content(
                chunk_size=1024 * 1024
            ):

                if chunk:

                    file.write(chunk)

    temporary_path.replace(output_path)

    return str(output_path)
