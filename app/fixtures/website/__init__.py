"""Load the small public-website fixture without network or production data."""

from importlib.resources import files


def pages() -> dict[str, str]:
    """Map controlled logical URLs to bundled HTML/XML content."""
    resource = files(__package__)
    return {
        "https://fixture.example/": resource.joinpath("index.html").read_text(),
        "https://fixture.example/policies": resource.joinpath(
            "policies.html"
        ).read_text(),
        "https://fixture.example/products": resource.joinpath(
            "products.html"
        ).read_text(),
        "https://fixture.example/sitemap.xml": resource.joinpath(
            "sitemap.xml"
        ).read_text(),
    }
