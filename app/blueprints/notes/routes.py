from flask import redirect, url_for, flash, request
from flask_login import login_required, current_user
from ...repositories.note_repository import NoteRepository
from ...extensions import db
from . import notes_bp

note_repo = NoteRepository()


@notes_bp.route("/<int:note_id>/delete", methods=["POST"])
@login_required
def delete(note_id):
    note = note_repo.get_by_id(note_id)
    redirect_url = request.args.get("next") or url_for("dashboard.index")
    if note and note.organization_id == current_user.organization_id:
        db.session.delete(note)
        db.session.commit()
        flash("Note deleted.", "info")
    return redirect(redirect_url)
