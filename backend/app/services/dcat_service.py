from app.config import settings
from app.models import Dataset


def dataset_to_dcat(dataset: Dataset, api_base: str | None = None) -> dict:
    base = api_base or f"{settings.frontend_url}/api/v1"
    publisher = None
    if dataset.organization:
        publisher = {
            "@type": "foaf:Organization",
            "foaf:name": dataset.organization.name,
            "dct:identifier": str(dataset.organization.id),
        }

    license_url = dataset.license.url if dataset.license else None

    distributions = []
    for resource in dataset.resources or []:
        download_url = f"{base}/datasets/{dataset.slug}/resources/{resource.id}/download"
        distributions.append(
            {
                "@type": "dcat:Distribution",
                "dct:title": resource.title,
                "dct:description": resource.description,
                "dcat:mediaType": resource.format,
                "dcat:byteSize": resource.size_bytes,
                "dcat:downloadURL": download_url,
                "dct:format": resource.format,
            }
        )

    return {
        "@context": {
            "dcat": "http://www.w3.org/ns/dcat#",
            "dct": "http://purl.org/dc/terms/",
            "foaf": "http://xmlns.com/foaf/0.1/",
        },
        "@type": "dcat:Dataset",
        "dct:identifier": str(dataset.id),
        "dct:title": dataset.title,
        "dct:description": dataset.description,
        "dcat:keyword": dataset.keywords or [],
        "dct:license": license_url,
        "dct:modified": dataset.updated_at.isoformat() if dataset.updated_at else None,
        "dct:issued": dataset.created_at.isoformat() if dataset.created_at else None,
        "dcat:contactPoint": publisher,
        "dcat:publisher": publisher,
        "dcat:distribution": distributions,
        "dcat:landingPage": f"{settings.frontend_url}/donnees/{dataset.slug}",
    }
