from pathlib import Path
from dataclasses import dataclass

folder_path = Path(__file__).parent


@dataclass(slots=True)
class SectionLine:
    section: str | None = None
    text: str | None = None


def chunk_by_headings(file_name: str) -> list[dict]:
    """Split a markdown guide at ## and ### headings.
    Returns one dict per section: {"section": heading text, "text": heading + body}.
    """
    f = open(folder_path / file_name, "r", encoding="utf-8")
    section_list = []

    text = ""
    with f:
        section_line = SectionLine()
        for file_line_number, line in enumerate(f, start=1):
            line = line.strip(" \n")
            if line.startswith("#"):
                if section_line is not None:
                    section_list.append(section_line)
                    section_line = SectionLine()

                section_line.section = line
                section_line.text = line + "."
            else:
                if line != "":
                    if section_line.text:
                        section_line.text += " " + line
                    else:
                        section_line.text = line
        if section_line is not None:
            section_list.append(section_line)

    return section_list


for chunk in chunk_by_headings("tamberline_850_guide.md"):
    print(f"{chunk} \n")
