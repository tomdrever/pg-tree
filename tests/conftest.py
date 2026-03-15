import pytest

SIMPLE_SAM_HEADER = (
    "@HD\tVN:1.6\tSO:coordinate\n"
    "@PG\tID:bwa\tPN:bwa\tVN:0.7.17\tCL:bwa mem ref.fa reads.fq\n"
    "@PG\tID:sort\tPN:samtools\tVN:1.19\tCL:samtools sort\tPP:bwa\n"
    "@PG\tID:markdup\tPN:picard\tVN:3.1.0\tCL:MarkDuplicates\tPP:sort\n"
)

BRANCHING_SAM_HEADER = (
    "@PG\tID:bwa\tPN:bwa\tVN:0.7.17\tCL:bwa mem ref.fa reads.fq\n"
    "@PG\tID:sort_coord\tPN:samtools\tVN:1.19\tCL:samtools sort -c\tPP:bwa\n"
    "@PG\tID:sort_name\tPN:samtools\tVN:1.19\tCL:samtools sort -n\tPP:bwa\n"
)

DISCONNECTED_SAM_HEADER = (
    "@PG\tID:bwa\tPN:bwa\tVN:0.7.17\tCL:bwa mem ref.fa reads.fq\n"
    "@PG\tID:sort\tPN:samtools\tVN:1.19\tCL:samtools sort\tPP:bwa\n"
    "@PG\tID:hisat2\tPN:hisat2\tVN:2.2.0\tCL:hisat2 -x ref -U reads.fq\n"
)


@pytest.fixture
def tmp_sam_file(tmp_path):
    def _make(content: str):
        p = tmp_path / "test.sam"
        p.write_text(content)
        return str(p)
    return _make
