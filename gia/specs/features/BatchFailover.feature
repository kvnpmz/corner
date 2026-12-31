Feature: Batch production model failover

  @BATCHFAILOVER01 @tested
  Scenario: Carry a checked workprint to another provider
    Given a simulated batch where Astra runs out of quota after a workprint
    When the supervisor restarts during the Opus attempt
    Then each film reaches review once with its original direction and evidence
    And the batch records both attempts against the same film budget
