from evaluation.schema import JOBS_DIR, load_labels

def test_every_label_loads_and_points_to_a_job_file():
    labels = load_labels()
    assert labels, "no label files found"
    for label in labels:
        assert (JOBS_DIR / label.job_file).exists(), f"{label.id}: missing job file {label.job_file}"

def test_label_ids_are_unique():
    ids = [label.id for label in load_labels()]
    assert len(ids) == len(set(ids))