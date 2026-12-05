from __future__ import annotations

from typing import Any

from pydantic import Field

from .common import WareraModel


class MapTransform(WareraModel):
    """TopoJSON quantization transform used to decode ``arcs``."""

    scale: list[float] = Field(default_factory=list)
    translate: list[float] = Field(default_factory=list)


class MapGeometryCollection(WareraModel):
    """A TopoJSON GeometryCollection; each geometry is kept as a raw dict."""

    type: str | None = None
    geometries: list[dict[str, Any]] = Field(default_factory=list)


class MapTopology(WareraModel):
    """A TopoJSON topology (quantized, delta-encoded ``arcs`` plus named ``objects``)."""

    type: str | None = None
    arcs: list[list[list[float]]] = Field(default_factory=list)
    transform: MapTransform | None = None
    bbox: list[float] = Field(default_factory=list)
    objects: dict[str, MapGeometryCollection] = Field(default_factory=dict)


class MapAttackLine(WareraModel):
    """An attack arrow on the map; points are ``[longitude, latitude]``."""

    from_: list[float] = Field(default_factory=list, alias="from")
    to: list[float] = Field(default_factory=list)


class MapDynamicData(WareraModel):
    """Map overlays that change often."""

    attack_lines: list[MapAttackLine] = Field(default_factory=list)


class MapOverseasLinkProperties(WareraModel):
    """The two regions an overseas link connects."""

    from_region_id: str | None = None
    to_region_id: str | None = None


class MapOverseasLink(WareraModel):
    """A GeoJSON Feature linking two regions across water."""

    type: str | None = None
    properties: MapOverseasLinkProperties | None = None
    geometry: dict[str, Any] | None = None


class MapFeatureCollection(WareraModel):
    """A GeoJSON FeatureCollection of overseas links."""

    type: str | None = None
    features: list[MapOverseasLink] = Field(default_factory=list)


class MapData(WareraModel):
    """The world map: TopoJSON topologies plus overlays."""

    map: MapTopology | None = None
    dynamic_data: MapDynamicData | None = None
    inner_countries_topo: MapTopology | None = None
    overseas_links: MapFeatureCollection | None = None
    updated_at: str | None = None
