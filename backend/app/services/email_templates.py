"""HTML email templates — style Ventriloc."""

from html import escape


def _base_template(title: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="fr">
<head><meta charset="utf-8"><title>{escape(title)}</title></head>
<body style="font-family:Inter,sans-serif;background:#F5F5F0;color:#1A1A1A;margin:0;padding:24px">
  <div style="max-width:560px;margin:0 auto;background:#fff;border:1px solid #E0E0E0;padding:32px">
    <p style="font-size:20px;font-weight:600;margin:0 0 8px">Data <span style="color:#E8590C">Guinée</span></p>
    <h1 style="font-size:18px;margin:24px 0 12px">{escape(title)}</h1>
    <div style="color:#5C5C5C;line-height:1.6">{body}</div>
    <p style="margin-top:32px;font-size:12px;color:#8A8A8A">République de Guinée — Open Data</p>
  </div>
</body>
</html>"""


def template_dataset_published(title: str, link: str) -> str:
    body = f"""<p>Le jeu de données <strong>{escape(title)}</strong> vient d'être publié.</p>
    <p><a href="{escape(link)}" style="color:#E8590C">Voir le jeu de données →</a></p>"""
    return _base_template("Nouveau jeu publié", body)


def template_dataset_updated(title: str, link: str) -> str:
    body = f"""<p>Le jeu <strong>{escape(title)}</strong> a été mis à jour (nouvelle version de ressource).</p>
    <p><a href="{escape(link)}" style="color:#E8590C">Consulter les mises à jour →</a></p>"""
    return _base_template("Jeu de données mis à jour", body)


def template_new_comment(dataset_title: str, link: str) -> str:
    body = f"""<p>Quelqu'un a répondu à votre commentaire sur <strong>{escape(dataset_title)}</strong>.</p>
    <p><a href="{escape(link)}" style="color:#E8590C">Voir la discussion →</a></p>"""
    return _base_template("Nouvelle réponse à votre commentaire", body)


def template_report_resolved(report_type: str) -> str:
    body = f"""<p>Votre signalement ({escape(report_type)}) a été traité par l'équipe de modération.</p>
    <p>Merci pour votre contribution à la qualité de la plateforme.</p>"""
    return _base_template("Signalement résolu", body)


def template_dataset_approved(title: str) -> str:
    body = f"""<p>Votre jeu <strong>{escape(title)}</strong> a été approuvé et est maintenant publié.</p>"""
    return _base_template("Jeu approuvé", body)


def template_dataset_rejected(title: str, reason: str) -> str:
    body = f"""<p>Votre jeu <strong>{escape(title)}</strong> a été rejeté.</p>
    <p><strong>Motif :</strong> {escape(reason)}</p>"""
    return _base_template("Jeu rejeté", body)


def template_export_ready(download_url: str) -> str:
    body = f"""<p>Votre export du catalogue est prêt au téléchargement.</p>
    <p><a href="{escape(download_url)}" style="color:#E8590C">Télécharger l'export →</a></p>
    <p style="font-size:12px;color:#8A8A8A">Ce lien est valable 7 jours.</p>"""
    return _base_template("Export catalogue prêt", body)
