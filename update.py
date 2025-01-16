#!/usr/bin/env python3

import io
import argparse
import tarfile
import urllib.request


def main() -> None:
    parser = argparse.ArgumentParser(description="Download and extract FreeType")
    parser.add_argument("version", help="FreeType version to download (e.g., 2.13.3)")
    parser.add_argument("path", help="Path to extract FreeType to")

    args = parser.parse_args()

    url = f"https://download.savannah.gnu.org/releases/freetype/freetype-{args.version}.tar.xz"

    print(f"Downloading {url}...")

    # Download the entire archive into memory; tarfile requires seeking.
    #
    # Use a user agent to avoid 406 errors that I don't understand.
    with urllib.request.urlopen(
        urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    ) as response:
        archive_data = response.read()

    print(f"Extracting {url}...")

    with io.BytesIO(archive_data) as archive_file:
        with tarfile.open(fileobj=archive_file, mode="r:xz") as tar:

            def strip_components(
                member: tarfile.TarInfo, depth: int
            ) -> tarfile.TarInfo:
                member.name = "/".join(member.name.split("/")[depth:])
                return member

            members = (
                strip_components(member, 1)
                for member in tar.getmembers()
                if not any(pattern in member.name for pattern in ("/builds/",))
                and any(
                    (
                        any(
                            member.name.endswith(pattern)
                            for pattern in (
                                "/docs/FTL.TXT",
                                "/ChangeLog",
                            )
                        ),
                        any(
                            pattern in member.name
                            for pattern in (
                                "/devel/",
                                "/include/",
                                "/src/",
                            )
                        ),
                    )
                )
            )
            tar.extractall(path=args.path, members=members)

    print("Done.")


if __name__ == "__main__":
    main()
