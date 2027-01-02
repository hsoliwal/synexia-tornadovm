#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$here/../.." && pwd)"
target="$repo/.m3/target/atomize-patternize"
inventory="$here/inventory.tsv"
manifest="$target/source-files.tsv"
receipt="$target/execution-receipt.tsv"
recipe="${SYNEXIA_ATOM_PATTERN_RECIPE:-com.synexia.m3.EveryModuleAtomPatternMastery}"

fail() {
  printf '%s\n' "$1" >&2
  exit "${2:-4}"
}

mkdir -p "$target"
# The receipt describes this invocation, never a previous successful run.
printf 'kind\tvalue\nanalysisStatus\tNOT_RUN\n' > "$receipt"
[[ -f "$inventory" && ! -L "$inventory" ]] || fail "M3_PLAN_INVENTORY_REQUIRED"
body="$target/source-files.body"
sorted="$target/source-files.sorted"

# Do not accept a partial traversal: process substitution hides find's exit status.
scan="$(mktemp "$target/source-scan.XXXXXX")"
# Keep the current status explicit until a complete receipt can be published.
postflight=''
receipt_stage=''
inventory_snapshot=''
receipt_ready=0
analysis_status=NOT_RUN
finish_receipt() {
  local rc=$?
  trap - EXIT
  rm -f -- "$scan" "$body" "$sorted"
  if [[ -n "$postflight" ]]; then rm -f -- "$postflight"; fi
  if [[ -n "$inventory_snapshot" ]]; then rm -f -- "$inventory_snapshot"; fi
  if [[ -n "$receipt_stage" ]]; then
    if ((receipt_ready)); then
      if ((rc != 0)) && [[ "$analysis_status" != NOT_RUN ]]; then
        analysis_status=FAIL
      fi
      if ! printf 'analysisStatus\t%s\n' "$analysis_status" >> "$receipt_stage" ||
         ! mv -f -- "$receipt_stage" "$receipt"; then
        rm -f -- "$receipt_stage"
        fail "M3_RECEIPT_PUBLICATION_FAILED"
      fi
    else
      rm -f -- "$receipt_stage"
    fi
  fi
  exit "$rc"
}
trap finish_receipt EXIT
inventory_snapshot="$(mktemp "$target/inventory-snapshot.XXXXXX")"
cat -- "$inventory" > "$inventory_snapshot" || fail "M3_INVENTORY_READ_FAILED"
inventory="$inventory_snapshot"
# Validate one inventory snapshot before consuming its declarations.
LC_ALL=C awk -F '\t' '
  NR==1 { if ($0!="kind\tvalue") bad=1; next }
  NF!=2 || $2=="" { bad=1; next }
  $1 ~ /^(schema|mode|root|inspectedFiles|contentRoot|boundRoot|contentFiles|javaFiles|pomFiles)$/ {
    if (++seen[$1]!=1) bad=1
    next
  }
  $1=="pom" || $1=="javaRoot" { next }
  { bad=1 }
  END {
    split("schema mode root inspectedFiles contentRoot boundRoot contentFiles javaFiles pomFiles", required, " ")
    for (i in required) if (seen[required[i]]!=1) bad=1
    exit (bad ? 1 : 0)
  }
' "$inventory" || fail "M3_INVENTORY_SCHEMA_INVALID"
[[ "$(awk -F $'\t' '$1=="schema" {print $2}' "$inventory")" == BOOTSTRAP_V1 ]] || fail "M3_INVENTORY_SCHEMA_INVALID"

# Use the same selection, ordering and byte checks before and after analysis.
snapshot_sources() {
  local output=$1 file rel kind bytes sha bytes_again sha_again
  : > "$body"
  find "$repo" \
      \( -type d \( -name .git -o -name .gradle -o -name .idea -o -name .mvn -o -name target -o -name build -o -name out -o -name node_modules -o -name generated-sources -o -name generated-test-sources -o -name vendor -o -name site-packages \) -prune \) -o \
      \( -type f \( -name '*.java' -o -name pom.xml \) -print0 \) > "$scan" || fail "M3_SOURCE_SCAN_FAILED"

  while IFS= read -r -d '' file; do
    case "$file" in
      "$repo"/*) rel="${file#"$repo"/}" ;;
      *) fail "M3_SOURCE_PATH_ESCAPE:$file" ;;
    esac
    case "$rel" in
      *$'\n'*|*$'\r'*|*$'\t'*) fail "M3_SOURCE_PATH_CONTROL_CHARACTER" ;;
    esac
    [[ -f "$file" && ! -L "$file" ]] || fail "M3_SOURCE_NOT_ORDINARY:$rel"
    if [[ "${file##*/}" == pom.xml ]]; then
      kind=POM
    else
      kind=JAVA
    fi
    bytes="$(wc -c < "$file" | tr -d '[:space:]')"
    sha="$(sha256sum -- "$file" | awk '{print $1}')"
    bytes_again="$(wc -c < "$file" | tr -d '[:space:]')"
    sha_again="$(sha256sum -- "$file" | awk '{print $1}')"
    [[ "$bytes" == "$bytes_again" && "$sha" == "$sha_again" ]] || \
      fail "M3_SOURCE_CHANGED_DURING_SCAN:$rel"
    printf '%s\t%s\t%s\t%s\n' "$kind" "$rel" "$bytes_again" "$sha_again" >> "$body"
  done < "$scan"

  LC_ALL=C sort -t $'\t' -k2,2 -k1,1 "$body" > "$sorted"
  {
    printf 'kind\tpath\tbytes\tsha256\n'
    cat "$sorted"
  } > "$output"
  rm -f -- "$body" "$sorted"
}

snapshot_sources "$manifest"
content_root="$(sha256sum -- "$manifest" | awk '{print $1}')"
content_files="$(( $(wc -l < "$manifest") - 1 ))"
expected_content_root="$(awk -F $'\t' '$1=="contentRoot" {print $2}' "$inventory")"
expected_content_files="$(awk -F $'\t' '$1=="contentFiles" {print $2}' "$inventory")"
expected_mode="$(awk -F $'\t' '$1=="mode" {print $2}' "$inventory")"
[[ "$expected_content_root" =~ ^[0-9a-f]{64}$ ]] || fail "M3_CONTENT_ROOT_REQUIRED"
[[ "$expected_content_files" =~ ^[0-9]+$ ]] || fail "M3_CONTENT_FILE_COUNT_REQUIRED"
[[ "$content_root" == "$expected_content_root" ]] || fail "M3_SOURCE_CONTENT_DRIFT expected=$expected_content_root actual=$content_root"
[[ "$content_files" == "$expected_content_files" ]] || fail "M3_SOURCE_FILE_SET_DRIFT expected=$expected_content_files actual=$content_files"

# Materialize the manifest roster once for both root checks and invocation.
pom_values="$(awk -F $'\t' 'NR>1 && $1=="POM" {print $2}' "$manifest")"
java_values="$(awk -F $'\t' 'NR>1 && $1=="JAVA" {print $2}' "$manifest")"
root_values="$(
  while IFS= read -r rel; do
    [[ -n "$rel" ]] || continue
    case "$rel" in
      src/main/java/*) root='src/main/java' ;;
      */src/main/java/*) root="${rel%%/src/main/java/*}/src/main/java" ;;
      src/test/java/*) root='src/test/java' ;;
      */src/test/java/*) root="${rel%%/src/test/java/*}/src/test/java" ;;
      src/it/java/*) root='src/it/java' ;;
      */src/it/java/*) root="${rel%%/src/it/java/*}/src/it/java" ;;
      src/integrationTest/java/*) root='src/integrationTest/java' ;;
      */src/integrationTest/java/*) root="${rel%%/src/integrationTest/java/*}/src/integrationTest/java" ;;
      *) root="$(dirname "$rel")" ;;
    esac
    printf '%s\n' "$root"
  done <<< "$java_values" | LC_ALL=C sort -u
)"
pom_rel=()
roots=()
while IFS= read -r rel; do
  if [[ -n "$rel" ]]; then pom_rel+=("$rel"); fi
done <<< "$pom_values"
while IFS= read -r root; do
  if [[ -n "$root" ]]; then roots+=("$root"); fi
done <<< "$root_values"

java_files="$(awk -F $'\t' 'NR>1 && $1=="JAVA" {n++} END {print n+0}' "$manifest")"
if ((java_files == 0)); then
  mode=NO_JAVA_SOURCE_ROOTS
elif ((${#pom_rel[@]})); then
  mode=MAVEN_REACTOR
else
  mode=EXTERNAL_ENVELOPE
fi
[[ "$mode" == "$expected_mode" ]] || fail "M3_PLAN_MODE_DRIFT expected=$expected_mode actual=$mode"
[[ "$java_files" == "$(awk -F $'\t' '$1=="javaFiles" {print $2}' "$inventory")" &&
   "${#pom_rel[@]}" == "$(awk -F $'\t' '$1=="pomFiles" {print $2}' "$inventory")" ]] ||
  fail "M3_PLAN_COUNT_DRIFT"
[[ "$pom_values" == "$(awk -F $'\t' '$1=="pom" {print $2}' "$inventory")" &&
   "$root_values" == "$(awk -F $'\t' '$1=="javaRoot" {print $2}' "$inventory")" ]] ||
  fail "M3_PLAN_ROSTER_DRIFT"

# Bootstrap inspectedFiles is historical, not a live non-Java file count.
inspected_files="$(awk -F $'\t' '$1=="inspectedFiles" {print $2}' "$inventory")"
[[ "$inspected_files" =~ ^(0|[1-9][0-9]{0,17})$ ]] && ((inspected_files >= content_files)) ||
  fail "M3_INSPECTED_COUNT_INVALID"
pom_join="${pom_values//$'\n'/$'\037'}"
root_join="${root_values//$'\n'/$'\037'}"
# Recompute the exact existing versioned bootstrap format.
plan_root="$(
  printf '%s\n%s\n%s\n%s\n%s' 'M3-REPOSITORY-ATOM-PATTERN-BOOTSTRAP/1' "$mode" "$pom_join" "$root_join" "$inspected_files" |
  sha256sum | awk '{print $1}'
)"
bound_root="$(
  printf '%s\n%s\n%s' 'M3-REPOSITORY-ATOM-PATTERN-BOOTSTRAP-BOUND/1' "$plan_root" "$content_root" |
  sha256sum | awk '{print $1}'
)"
[[ "$plan_root" == "$(awk -F $'\t' '$1=="root" {print $2}' "$inventory")" ]] ||
  fail "M3_PLAN_ROOT_DRIFT"
[[ "$bound_root" == "$(awk -F $'\t' '$1=="boundRoot" {print $2}' "$inventory")" ]] ||
  fail "M3_BOUND_ROOT_DRIFT"

receipt_stage="$(mktemp "$target/execution-receipt.XXXXXX")"
chmod --reference="$receipt" "$receipt_stage"
{
  printf 'kind\tvalue\n'
  printf 'mode\t%s\n' "$mode"
  printf 'contentRoot\t%s\n' "$content_root"
  printf 'contentFiles\t%s\n' "$content_files"
  printf 'inventoryRoot\t%s\n' "$plan_root"
  printf 'boundRoot\t%s\n' "$bound_root"
  printf 'recipe\t%s\n' "$recipe"
} > "$receipt_stage"
receipt_ready=1

if ((java_files == 0)); then
  analysis_status=NO_JAVA_SOURCE_ROOTS
  echo "NO_JAVA_SOURCE_ROOTS"
  exit 0
fi

version="${SYNEXIA_RECIPE_VERSION:?set SYNEXIA_RECIPE_VERSION to an installed synexia-openrewrite-recipes version}"
plugin="${SYNEXIA_REWRITE_PLUGIN_VERSION:-5.23.1}"
artifact="com.synexia:synexia-openrewrite-recipes:${version}"
printf 'recipeArtifact\t%s\npluginVersion\t%s\n' "$artifact" "$plugin" >> "$receipt_stage"

if [[ -x "$repo/mvnw" ]]; then
  maven=("$repo/mvnw")
elif command -v mvn >/dev/null 2>&1; then
  maven=("$(command -v mvn)")
else
  fail "MAVEN_REQUIRED" 2
fi

rewrite() {
  analysis_status=FAIL
  "${maven[@]}" -B -ntp "$@" \
    "org.openrewrite.maven:rewrite-maven-plugin:${plugin}:dryRunNoFork" \
    "-Drewrite.recipeArtifactCoordinates=${artifact}" \
    "-Drewrite.activeRecipes=${recipe}" \
    -Drewrite.exportDatatables=true \
    -Drewrite.failOnInvalidActiveRecipes=true \
    -Drewrite.failOnDryRunResults=false
}

# A successful tool exit cannot confirm that its inputs are still current.
finish_analysis() {
  local current_root
  postflight="$(mktemp "$target/postflight.XXXXXX")"
  snapshot_sources "$postflight"
  current_root="$(sha256sum -- "$postflight" | awk '{print $1}')"
  [[ "$current_root" == "$content_root" ]] || fail "M3_POSTFLIGHT_CONTENT_DRIFT M3_SOURCE_CHANGED_DURING_ANALYSIS"
  cmp -s -- "$postflight" "$manifest" || fail "M3_POSTFLIGHT_MANIFEST_DRIFT M3_SOURCE_CHANGED_DURING_ANALYSIS"
  cmp -s -- "$inventory_snapshot" "$here/inventory.tsv" || fail "M3_POSTFLIGHT_INVENTORY_DRIFT"
  analysis_status=PASS
}

if ((${#pom_rel[@]} > 4096)); then
  fail "MAVEN_POM_LIMIT" 3
fi

if ((${#pom_rel[@]})); then
  for rel in "${pom_rel[@]}"; do
    rewrite -N -f "$repo/$rel"
  done
  finish_analysis
  exit 0
fi

if ((${#roots[@]} == 0)); then
  fail "NO_JAVA_SOURCE_ROOTS"
fi
if ((${#roots[@]} > 4096)); then
  fail "REPOSITORY_SOURCE_ROOT_LIMIT" 3
fi

pom="$target/pom.xml"
cat > "$pom" <<'POM'
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <groupId>com.synexia.analysis</groupId>
  <artifactId>external-donor-analysis-envelope</artifactId>
  <version>1.0-SNAPSHOT</version>
  <properties>
    <maven.compiler.release>21</maven.compiler.release>
    <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
  </properties>
  <build>
    <sourceDirectory>${m3.source.root}</sourceDirectory>
  </build>
</project>
POM

for root in "${roots[@]}"; do
  rewrite -f "$pom" "-Dm3.source.root=$repo/$root"
done
finish_analysis
